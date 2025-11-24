import sqlite3

class TwoDigitCodeTester:
    def __init__(self, db_path='call_sign_history.db'):
        self.db_path = db_path
        
    def connect_db(self):
        """连接到数据库"""
        try:
            conn = sqlite3.connect(self.db_path)
            print(f"已连接到数据库: {self.db_path}")
            return conn
        except Exception as e:
            print(f"数据库连接失败: {e}")
            return None
    
    def test_call_sign(self, call_sign):
        """测试指定呼号的第3、4位匹配"""
        print(f"\n=== 测试呼号: '{call_sign}' ===")
        
        # 检查呼号长度是否足够
        if len(call_sign) < 4:
            print(f"呼号 '{call_sign}' 长度不足4位，无法提取第3、4位字符")
            return
        
        # 提取第3、4位字符（索引2和3）
        two_digit_code = call_sign[2:4].upper()
        print(f"第3-4位字符 (索引2-3): '{two_digit_code}'")
        
        # 查询数据库中对应的地区
        conn = self.connect_db()
        if conn is None:
            return
        
        cursor = conn.cursor()
        try:
            # 查询两位代码对应的地区
            cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?', (two_digit_code,))
            result = cursor.fetchone()
            
            if result:
                print(f"数据库匹配结果: '{two_digit_code}' -> '{result[1]}'")
            else:
                print(f"数据库中未找到两位代码 '{two_digit_code}' 对应的规则")
                
                # 尝试查询第3位字符
                third_char = call_sign[2].upper()
                cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?', (third_char,))
                third_char_result = cursor.fetchone()
                if third_char_result:
                    print(f"第3位字符 '{third_char}' 匹配结果: '{third_char_result[1]}'")
                else:
                    print(f"数据库中未找到第3位字符 '{third_char}' 对应的规则")
        except Exception as e:
            print(f"数据库查询错误: {e}")
        finally:
            conn.close()
            
    def run_all_tests(self):
        """运行所有测试用例"""
        # 重点测试的呼号
        test_cases = [
            'BN2AA',  # 之前失败的测试用例 - 应该匹配黑龙江省
            'BD2AA',  # 应该匹配黑龙江省
            'BH2VLF', # 成功的测试用例 - 应该匹配辽宁省
            'BG2XYZ', # 之前失败的测试用例
            'BD3TEST', # 之前失败的测试用例
            'BA7DEMO'  # 之前失败的测试用例
        ]
        
        # 测试所有呼号
        for call_sign in test_cases:
            self.test_call_sign(call_sign)
            
        print("\n=== 测试完成 ===")
        
# 运行测试
if __name__ == "__main__":
    tester = TwoDigitCodeTester()
    tester.run_all_tests()