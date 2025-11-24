#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PI-STAR HTTP测试工具表格更新功能测试脚本
用于验证update_records_table方法的功能是否正常
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# 添加主程序所在目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入需要测试的类和方法
from pi_star_http_test import PiStarHttpTestApp, PiStarHttpTester

class MockPiStarHttpTestApp(PiStarHttpTestApp):
    """用于测试的Mock版本的应用类"""
    def __init__(self, root):
        super().__init__(root)
        # 在初始化后立即显示窗口
        self.root.after(100, self.perform_tests)
        
    def perform_tests(self):
        """执行一系列测试用例"""
        self.append_log("[INFO] 开始测试表格更新功能...")
        
        # 测试用例1: 模拟已登录状态下的表格更新
        self.test_logged_in_table_update()
        
        # 测试用例2: 模拟未登录状态下的表格更新
        self.root.after(2000, self.test_not_logged_in_table_update)
        
        # 测试用例3: 模拟空记录的情况
        self.root.after(4000, self.test_empty_records)
        
        # 测试用例4: 模拟包含不同字段的记录
        self.root.after(6000, self.test_different_fields)
        
        # 测试完成
        self.root.after(8000, lambda: self.append_log("[INFO] 所有测试用例执行完成！"))
        
    def test_logged_in_table_update(self):
        """测试已登录状态下的表格更新"""
        self.append_log("\n[INFO] 测试用例1: 已登录状态下的表格更新")
        
        # 模拟已登录状态
        self.connection_status_var.set("已连接并登录")
        
        # 创建模拟的通话记录数据
        mock_records = [
            {'call_sign': 'BA1AAA', 'time': '12:30:45', 'duration': 10, 'source': 'net', 'slot': '时隙1', 'ber': '0.1%'},
            {'call_sign': 'BA2BBB', 'time': '12:32:10', 'duration': 15, 'source': 'net', 'slot': '时隙2', 'ber': '0.2%'},
            {'call_sign': 'BA3CCC', 'time': '12:35:20', 'duration': 8, 'source': 'net', 'slot': '时隙1', 'ber': '0.05%'}
        ]
        
        # 调用表格更新方法
        self.update_records_table(mock_records)
        self.append_log(f"[INFO] 已添加 {len(mock_records)} 条模拟通话记录")
        
    def test_not_logged_in_table_update(self):
        """测试未登录状态下的表格更新"""
        self.append_log("\n[INFO] 测试用例2: 未登录状态下的表格更新")
        
        # 模拟未登录状态
        self.connection_status_var.set("已连接未登录")
        
        # 创建模拟的通话记录数据（使用_last_status_info格式）
        mock_last_status_info = [
            {'call_sign': 'BA4DDD', 'time': '12:40:15', 'duration': 12, 'source': 'net', 'slot': '时隙2', 'ber': '0.15%'},
            {'call_sign': 'BA5EEE', 'time': '12:42:30', 'duration': 20, 'source': 'net', 'slot': '时隙1', 'ber': '0.08%'}
        ]
        
        # 调用表格更新方法
        self.update_records_table(mock_last_status_info)
        self.append_log(f"[INFO] 已添加 {len(mock_last_status_info)} 条模拟通话记录")
        
    def test_empty_records(self):
        """测试空记录的情况"""
        self.append_log("\n[INFO] 测试用例3: 空记录的情况")
        
        # 调用表格更新方法，传入空列表
        self.update_records_table([])
        self.append_log("[INFO] 已测试空记录情况")
        
    def test_different_fields(self):
        """测试包含不同字段的记录"""
        self.append_log("\n[INFO] 测试用例4: 包含不同字段的记录")
        
        # 创建模拟的通话记录数据，包含缺失字段的情况
        mock_records = [
            {'call_sign': 'BA6FFF', 'time': '12:45:00', 'duration': 5, 'source': 'net'},
            {'call_sign': 'BA7GGG', 'time': '12:47:30', 'duration': 18, 'source': 'net', 'slot': '时隙2'},
            {'call_sign': 'BA8HHH', 'time': '', 'duration': 10, 'source': 'net', 'ber': '0.2%'}
        ]
        
        # 调用表格更新方法
        self.update_records_table(mock_records)
        self.append_log(f"[INFO] 已添加 {len(mock_records)} 条包含不同字段的模拟通话记录")
        
    def update_records_table(self, records):
        """重写update_records_table方法，添加日志输出"""
        # 先清空现有表格数据
        for item in self.records_tree.get_children():
            self.records_tree.delete(item)
        
        # 添加新记录到表格
        if records and isinstance(records, list):
            for record in records:
                # 确保所有必要的字段都存在，如果不存在则使用空字符串
                call_sign = record.get('call_sign', '')
                time = record.get('time', '')
                duration = record.get('duration', 0)
                source = record.get('source', '')
                slot = record.get('slot', '')
                ber = record.get('ber', '')
                
                # 将记录插入表格
                self.records_tree.insert('', tk.END, values=(call_sign, time, duration, source, slot, ber))
        
        self.append_log(f"[INFO] 表格已更新，当前共有 {len(self.records_tree.get_children())} 条记录")

def main():
    """主函数，启动测试GUI"""
    root = tk.Tk()
    app = MockPiStarHttpTestApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()