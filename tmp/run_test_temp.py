def run_test(self):
        """运行测试"""
        # 获取输入值
        host = self.host_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        # 验证输入
        if not host:
            self.append_log("[ERROR] 请输入盒子地址")
            return
        
        # 禁用测试按钮，防止重复点击
        self.test_button.config(state=tk.DISABLED)
        
        # 创建测试器并运行测试
        tester = PiStarHttpTester(
            host=host,
            username=username,
            password=password,
            timeout=10  # 固定超时时间为10秒
        )
        
        # 设置日志回调函数
        tester.set_log_callback(self.append_log)
        
        # 检查当前是否已连接并登录，如果是，则跳过登录步骤
        current_status = self.connection_status_var.get()
        if "已连接并登录" in current_status:
            # 已经登录成功，跳过登录步骤直接获取状态信息
            def test_thread():
                try:
                    # 只获取状态信息，跳过连接和登录
                    tester._log('info', f"===== PI-STAR HTTP测试开始 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) =====")
                    # 由于是新创建的tester实例，需要重新设置认证信息和登录状态标志
                    tester.session.auth = (username, password)
                    tester.is_logged_in = True
                    status_info = tester.get_status_info()
                    if status_info:
                        tester._log('info', "测试成功：已成功获取PI-STAR盒子状态信息")
                        
                        # 将抓取的呼号按先后顺序填入备选框
                        if isinstance(status_info, list):
                            call_signs = [record['call_sign'] for record in status_info]
                            # 去除连续重复的呼号，只保留一个
                            unique_call_signs = []
                            for call_sign in call_signs:
                                if not unique_call_signs or call_sign != unique_call_signs[-1]:
                                    unique_call_signs.append(call_sign)
                            # 清空所有备选框
                            for entry in self.alternative_entries:
                                entry.delete(0, tk.END)
                            # 将去重后的呼号按顺序填入备选框
                            for i, call_sign in enumerate(unique_call_signs):
                                if i < len(self.alternative_entries):
                                    self.alternative_entries[i].delete(0, tk.END)
                                    self.alternative_entries[i].insert(0, call_sign)
                            # 更新传输模式显示
                            if hasattr(tester, 'transmitted_mode') and tester.transmitted_mode:
                                self.root.after(0, lambda: self.transmitted_mode_var.set(tester.transmitted_mode))
                finally:
                    # 测试结束后，重新启用测试按钮
                    self.root.after(0, lambda: self.test_button.config(state=tk.NORMAL))
        else:
            # 未登录或连接状态未知，运行完整测试流程
            def test_thread():
                try:
                    tester.run_full_test()
                    # 检查是否获取了状态信息
                    if hasattr(tester, '_last_status_info') and tester._last_status_info:
                        # 将抓取的呼号按先后顺序填入备选框
                        if isinstance(tester._last_status_info, list):
                            call_signs = [record['call_sign'] for record in tester._last_status_info]
                            # 去除连续重复的呼号，只保留一个
                            unique_call_signs = []
                            for call_sign in call_signs:
                                if not unique_call_signs or call_sign != unique_call_signs[-1]:
                                    unique_call_signs.append(call_sign)
                            # 清空所有备选框
                            for entry in self.alternative_entries:
                                entry.delete(0, tk.END)
                            # 将去重后的呼号按顺序填入备选框
                            for i, call_sign in enumerate(unique_call_signs):
                                if i < len(self.alternative_entries):
                                    self.alternative_entries[i].delete(0, tk.END)
                                    self.alternative_entries[i].insert(0, call_sign)
                            # 更新传输模式显示
                            if hasattr(tester, 'transmitted_mode') and tester.transmitted_mode:
                                self.root.after(0, lambda: self.transmitted_mode_var.set(tester.transmitted_mode))
                finally:
                    # 测试结束后，重新启用测试按钮
                    self.root.after(0, lambda: self.test_button.config(state=tk.NORMAL))
        
        # 启动测试线程
        thread = threading.Thread(target=test_thread)
        thread.daemon = True  # 设置为守护线程，主程序退出时自动终止
        thread.start()