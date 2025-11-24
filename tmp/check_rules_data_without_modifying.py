import sqlite3

class CallSignRulesChecker:
    def __init__(self, db_path='call_sign_history.db'):
        self.db_path = db_path
        self.check_rules_data()
        
    def check_rules_data(self):
        """检查chinese_call_sign_rules表中的数据，不修改数据库结构"""
        try:
            # 连接数据库
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            print(f"正在检查数据库: {self.db_path}")
            
            # 检查chinese_call_sign_rules表是否存在
            cursor.execute("""
            SELECT name FROM sqlite_master WHERE type='table' AND name='chinese_call_sign_rules'
            """)
            table_exists = cursor.fetchone() is not None
            
            if not table_exists:
                print("错误: chinese_call_sign_rules表不存在")
                return
            
            # 查询表中的规则数量
            cursor.execute("SELECT COUNT(*) FROM chinese_call_sign_rules")
            count = cursor.fetchone()[0]
            print(f"chinese_call_sign_rules表中包含 {count} 条规则")
            
            # 查询表结构（只读取，不修改）
            cursor.execute("PRAGMA table_info(chinese_call_sign_rules)")
            columns = cursor.fetchall()
            column_names = [col[1] for col in columns]
            print(f"当前表列: {', '.join(column_names)}")
            
            # 查询前10条规则数据
            print("\n前10条规则数据:")
            cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules LIMIT 10")
            rules = cursor.fetchall()
            
            if rules:
                for i, rule in enumerate(rules, 1):
                    prefix, district = rule
                    print(f"{i}. 前缀: '{prefix}', 地区: '{district}'")
            else:
                print("警告: chinese_call_sign_rules表中没有数据")
                self.suggest_rules()
            
            # 测试几个呼号的匹配
            print("\n测试呼号匹配:")
            test_calls = ['BH2VLF', 'BA1AA', 'BD2AA', 'BG3AA', 'BI4AA']
            
            for call in test_calls:
                # 模拟识别逻辑
                province = self._simulate_province_recognition(cursor, call)
                if province:
                    print(f"呼号 {call}: 识别到省份 '{province}'")
                else:
                    print(f"呼号 {call}: 未识别到省份")
            
        except sqlite3.Error as e:
            print(f"数据库操作错误: {str(e)}")
        finally:
            if conn:
                conn.close()
                
    def _simulate_province_recognition(self, cursor, call_sign):
        """模拟呼号省份识别过程，但不修改数据库"""
        if not call_sign or len(call_sign) < 4:
            return None
        
        try:
            # 尝试匹配第3-4位字符（索引2和3）
            region_code = call_sign[2:4].upper()
            cursor.execute(
                'SELECT district FROM chinese_call_sign_rules WHERE prefix = ?',
                (region_code,)
            )
            result = cursor.fetchone()
            
            if result:
                return result[0]
            
            # 如果没有匹配到2位代码，尝试匹配第3位单个字符
            char = call_sign[2].upper()
            cursor.execute(
                'SELECT district FROM chinese_call_sign_rules WHERE prefix = ?',
                (char,)
            )
            result = cursor.fetchone()
            
            if result:
                return result[0]
            
            return None
        except:
            return None
            
    def suggest_rules(self):
        """提供添加规则的建议，但不实际执行"""
        print("\n建议添加一些基本的呼号规则，例如:")
        print("1. '1' 对应 '北京市'")
        print("2. '2A' 到 '2H' 对应 '黑龙江省'")
        print("3. '2I' 到 '2J' 对应 '吉林省'")
        print("4. '2V' 对应 '辽宁省'")
        print("\n您可以使用以下SQL语句手动添加这些规则:")
        print("INSERT INTO chinese_call_sign_rules (prefix, district) VALUES ('1', '北京市');")
        print("INSERT INTO chinese_call_sign_rules (prefix, district) VALUES ('2V', '辽宁省');")
        # 可以添加更多示例

# 运行检查程序
def main():
    checker = CallSignRulesChecker()
    
if __name__ == '__main__':
    main()