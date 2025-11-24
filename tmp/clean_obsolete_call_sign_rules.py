import sqlite3
import os

class CallSignRulesCleaner:
    def __init__(self, db_path='call_sign_history.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """连接到数据库"""
        if not os.path.exists(self.db_path):
            print(f"错误: 数据库文件 {self.db_path} 不存在")
            return False
        
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        return True
    
    def disconnect(self):
        """断开数据库连接"""
        if self.conn:
            self.conn.close()
    
    def remove_obsolete_rules(self):
        """移除过时的呼号映射规则"""
        if not self.conn:
            print("错误: 未连接到数据库")
            return
        
        print("=== 开始清理过时的呼号映射规则 ===")
        
        # 1. 移除数字地区代码规则 ('0'到'9')
        self._remove_rules_by_pattern(r'^[0-9]$', "数字地区代码规则")
        
        # 2. 移除字母地区代码规则 ('A'到'Z'，单个字符)
        self._remove_rules_by_pattern(r'^[A-Z]$', "字母地区代码规则")
        
        # 3. 移除特定的呼号类型前缀规则
        specific_prefixes = ['BA', 'BD', 'BG', 'BH', 'BY']
        self._remove_rules_by_prefixes(specific_prefixes, "呼号类型前缀规则")
        
        # 4. 移除两位数字字母混合代码规则 (如 '2A', '2B' 等)
        self._remove_rules_by_pattern(r'^[0-9][A-Z]$', "两位数字字母混合代码规则")
        
        print("\n=== 清理完成 ===")
        self._print_rule_summary()
    
    def _remove_rules_by_pattern(self, pattern, rule_type):
        """根据正则表达式模式移除规则"""
        query = '''
        SELECT COUNT(*) FROM chinese_call_sign_rules WHERE prefix REGEXP ?
        '''
        
        try:
            # 由于SQLite默认不支持REGEXP，我们使用LIKE和GLOB的组合
            # 对于数字地区代码
            if pattern == r'^[0-9]$':
                self.cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix GLOB "[0-9]"')
            # 对于字母地区代码
            elif pattern == r'^[A-Z]$':
                self.cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix GLOB "[A-Z]"')
            # 对于两位数字字母混合代码
            elif pattern == r'^[0-9][A-Z]$':
                self.cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 AND prefix GLOB "[0-9][A-Z]"')
            
            count = self.cursor.fetchone()[0]
            
            if count > 0:
                print(f"发现 {count} 条{rule_type}")
                
                # 执行删除操作
                if pattern == r'^[0-9]$':
                    self.cursor.execute('DELETE FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix GLOB "[0-9]"')
                elif pattern == r'^[A-Z]$':
                    self.cursor.execute('DELETE FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix GLOB "[A-Z]"')
                elif pattern == r'^[0-9][A-Z]$':
                    self.cursor.execute('DELETE FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 AND prefix GLOB "[0-9][A-Z]"')
                
                self.conn.commit()
                print(f"已移除 {count} 条{rule_type}")
            else:
                print(f"未发现{rule_type}")
        except Exception as e:
            print(f"移除{rule_type}时发生错误: {str(e)}")
    
    def _remove_rules_by_prefixes(self, prefixes, rule_type):
        """根据前缀列表移除规则"""
        if not prefixes:
            return
        
        placeholders = ', '.join(['?' for _ in prefixes])
        query = f"SELECT COUNT(*) FROM chinese_call_sign_rules WHERE prefix IN ({placeholders})"
        
        try:
            self.cursor.execute(query, prefixes)
            count = self.cursor.fetchone()[0]
            
            if count > 0:
                print(f"发现 {count} 条{rule_type}")
                
                # 执行删除操作
                delete_query = f"DELETE FROM chinese_call_sign_rules WHERE prefix IN ({placeholders})"
                self.cursor.execute(delete_query, prefixes)
                self.conn.commit()
                print(f"已移除 {count} 条{rule_type}")
            else:
                print(f"未发现{rule_type}")
        except Exception as e:
            print(f"移除{rule_type}时发生错误: {str(e)}")
    
    def _print_rule_summary(self):
        """打印清理后的规则统计信息"""
        try:
            self.cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules')
            total_rules = self.cursor.fetchone()[0]
            
            self.cursor.execute('SELECT DISTINCT district FROM chinese_call_sign_rules')
            total_districts = len(self.cursor.fetchall())
            
            print(f"\n=== 清理后的数据库规则统计 ===")
            print(f"总规则数: {total_rules}")
            print(f"覆盖地区数: {total_districts}")
            
            # 显示一些剩余规则的示例
            self.cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules LIMIT 10')
            remaining_rules = self.cursor.fetchall()
            
            if remaining_rules:
                print("\n剩余规则示例:")
                for prefix, district in remaining_rules:
                    print(f"  {prefix} -> {district}")
        except Exception as e:
            print(f"打印规则统计时发生错误: {str(e)}")


if __name__ == "__main__":
    # 创建清理器实例
    cleaner = CallSignRulesCleaner()
    
    # 连接数据库
    if cleaner.connect():
        try:
            # 移除过时规则
            cleaner.remove_obsolete_rules()
        finally:
            # 断开连接
            cleaner.disconnect()
    else:
        print("无法连接到数据库，清理操作已取消")