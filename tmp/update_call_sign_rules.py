import sqlite3

class CallSignRuleManager:
    def __init__(self, db_path='call_sign_history.db'):
        self.db_path = db_path
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """连接到数据库"""
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
    
    def disconnect(self):
        """断开数据库连接"""
        if self.conn:
            self.conn.close()
    
    def get_existing_rules(self):
        """获取所有已存在的呼号规则"""
        self.cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules')
        return {row[0]: row[1] for row in self.cursor.fetchall()}
    
    def add_missing_rules(self, new_rules):
        """添加缺少的呼号规则"""
        existing_rules = self.get_existing_rules()
        rules_to_add = []
        
        for prefix, district_info in new_rules.items():
            if prefix not in existing_rules:
                # 检查district_info的类型
                if isinstance(district_info, tuple):
                    # 如果是元组，确保有足够的元素
                    district = district_info[0] if len(district_info) > 0 else None
                    region = district_info[1] if len(district_info) > 1 else None
                    call_sign_type = district_info[2] if len(district_info) > 2 else None
                    description = district_info[3] if len(district_info) > 3 else f'{district}呼号代码'
                else:
                    # 如果不是元组，假设只是地区名称
                    district = district_info
                    region = None
                    call_sign_type = None
                    description = f'{district}呼号代码'
                
                rules_to_add.append((prefix, district, region, call_sign_type, description))
        
        if rules_to_add:
            self.cursor.executemany(
                'INSERT INTO chinese_call_sign_rules (prefix, district, region, call_sign_type, description) VALUES (?, ?, ?, ?, ?)',
                rules_to_add
            )
            self.conn.commit()
            print(f"已添加 {len(rules_to_add)} 条新规则")
        else:
            print("没有需要添加的新规则")
    
    def print_rule_summary(self):
        """打印规则统计信息"""
        self.cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules')
        total_rules = self.cursor.fetchone()[0]
        
        self.cursor.execute('SELECT DISTINCT district FROM chinese_call_sign_rules')
        total_districts = len(self.cursor.fetchall())
        
        self.cursor.execute('SELECT prefix FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2')
        two_digit_rules = len(self.cursor.fetchall())
        
        print(f"\n=== 数据库规则统计 ===")
        print(f"总规则数: {total_rules}")
        print(f"覆盖地区数: {total_districts}")
        print(f"两位代码规则数: {two_digit_rules}")
        
        # 显示一些两位代码规则的示例
        self.cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 LIMIT 10')
        print("\n前10个两位代码规则示例:")
        for prefix, district in self.cursor.fetchall():
            print(f"  {prefix} -> {district}")


# 定义需要添加的两位代码规则
# 格式: { '代码': ('地区', '区域', '呼号类型', '描述') }
# 暂时不需要添加新的规则，已移除过时的映射代码
additional_two_digit_rules = {
    # 如果需要添加新规则，请在这里定义
}

# 主程序
if __name__ == '__main__':
    print("更新中国呼号规则数据库...")
    
    # 创建规则管理器实例
    manager = CallSignRuleManager()
    
    try:
        # 连接到数据库
        manager.connect()
        
        # 添加缺少的规则
        manager.add_missing_rules(additional_two_digit_rules)
        
        # 打印规则统计信息
        manager.print_rule_summary()
        
    except sqlite3.Error as e:
        print(f"数据库操作错误: {str(e)}")
    finally:
        # 断开数据库连接
        manager.disconnect()
        
    print("\n呼号规则更新完成！")