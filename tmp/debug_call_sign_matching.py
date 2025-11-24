from chinese_call_sign_database import ChineseCallSignDatabase

class CallSignMatcherDebugger:
    def __init__(self):
        # 初始化数据库连接
        self.db = ChineseCallSignDatabase('call_sign_history.db')
        print("已连接到call_sign_history.db数据库")
    
    def debug_matching(self, call_sign, expected_district):
        """调试指定呼号的匹配过程"""
        print(f"\n=== 调试呼号匹配: '{call_sign}' ===")
        print(f"预期地区: '{expected_district}'")
        
        # 分解呼号，显示各个位置的字符
        print(f"呼号组成: {list(call_sign)}")
        if len(call_sign) >= 4:
            print(f"第3-4位字符 (索引2-3): '{call_sign[2:4]}'")
        if len(call_sign) >= 3:
            print(f"第3位字符 (索引2): '{call_sign[2]}'")
        
        # 测试完整的匹配过程
        info = self.db.get_call_sign_info(call_sign)
        print(f"完整匹配结果: {info}")
        
        # 测试各个可能的前缀
        self._test_possible_prefixes(call_sign)
        
        # 输出匹配结果评估
        if info and info.get('district') == expected_district:
            print("✅ 匹配成功！")
        else:
            print("❌ 匹配失败！")
    
    def _test_possible_prefixes(self, call_sign):
        """测试各种可能的前缀匹配"""
        # 连接数据库
        conn = self.db._connect_db()  # 注意：这依赖于内部实现，仅供调试
        if conn is None:
            print("无法连接到数据库")
            return
        
        cursor = conn.cursor()
        
        # 测试前3个字符的前缀
        print("\n测试前3个字符的前缀:")
        max_prefix_len = min(3, len(call_sign))
        for i in range(max_prefix_len, 1, -1):
            prefix = call_sign[:i].upper()
            cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?', (prefix,))
            result = cursor.fetchone()
            print(f"  前缀 '{prefix}': {result}")
        
        # 测试第3-4位字符的两位代码
        print("\n测试第3-4位字符的两位代码:")
        if len(call_sign) >= 4:
            two_digit_code = call_sign[2:4].upper()
            cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?', (two_digit_code,))
            result = cursor.fetchone()
            print(f"  两位代码 '{two_digit_code}': {result}")
        else:
            print("  呼号长度不足4位，无法测试两位代码")
        
        # 测试第3位字符
        print("\n测试第3位字符:")
        if len(call_sign) >= 3:
            third_char = call_sign[2].upper()
            cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?', (third_char,))
            result = cursor.fetchone()
            print(f"  第3位字符 '{third_char}': {result}")
        else:
            print("  呼号长度不足3位，无法测试第3位字符")
        
        # 关闭数据库连接
        conn.close()
    
    def _connect_db(self):
        """模拟内部数据库连接方法"""
        try:
            import sqlite3
            return sqlite3.connect(self.db.db_path)
        except Exception as e:
            print(f"数据库连接失败: {e}")
            return None
    
    def run_all_tests(self):
        """运行所有测试用例"""
        test_cases = [
            ('BN2AA', '黑龙江省'),   # 失败的测试用例1
            ('BG2XYZ', '河北省'),    # 失败的测试用例2
            ('BD3TEST', '内蒙古自治区'), # 失败的测试用例3
            ('BA7DEMO', '辽宁省'),   # 失败的测试用例4
            ('BH2VLF', '辽宁省'),    # 成功的测试用例1
            ('BA1AA', '北京市'),     # 成功的测试用例2
        ]
        
        for call_sign, expected_district in test_cases:
            self.debug_matching(call_sign, expected_district)
        
        print("\n=== 调试完成 ===")

# 运行调试器
if __name__ == "__main__":
    debugger = CallSignMatcherDebugger()
    debugger.run_all_tests()