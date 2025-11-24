import sqlite3

# 连接到数据库
db_path = 'call_sign_history.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f"连接数据库: {db_path}")

# 检查chinese_call_sign_rules表是否存在
try:
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chinese_call_sign_rules'")
    table_exists = cursor.fetchone()
    
    if not table_exists:
        print("chinese_call_sign_rules表不存在")
    else:
        print("chinese_call_sign_rules表存在")
        
        # 检查表结构
        print("\n表结构:")
        cursor.execute("PRAGMA table_info(chinese_call_sign_rules)")
        columns = cursor.fetchall()
        for column in columns:
            print(f"列: {column[1]}, 类型: {column[2]}")
        
        # 查询所有规则
        print("\n数据库中存储的呼号规则:")
        cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules ORDER BY prefix")
        rules = cursor.fetchall()
        
        if not rules:
            print("没有找到任何呼号规则")
        else:
            print(f"共找到 {len(rules)} 条规则")
            print("\n前缀 -> 地区:")
            
            # 按规则长度分组显示
            rules_by_length = {}
            for rule in rules:
                prefix = rule[0]
                district = rule[1]
                length = len(prefix)
                
                if length not in rules_by_length:
                    rules_by_length[length] = []
                rules_by_length[length].append((prefix, district))
            
            # 显示3位和4位规则
            print("\n===== 3位规则 =====")
            if 3 in rules_by_length:
                for prefix, district in rules_by_length[3]:
                    print(f"{prefix} -> {district}")
            else:
                print("无3位规则")
            
            print("\n===== 4位规则 =====")
            if 4 in rules_by_length:
                for prefix, district in rules_by_length[4]:
                    print(f"{prefix} -> {district}")
            else:
                print("无4位规则")
            
            # 也显示2位规则，因为系统可能也使用2位规则进行匹配
            print("\n===== 2位规则 =====")
            if 2 in rules_by_length:
                for prefix, district in rules_by_length[2]:
                    print(f"{prefix} -> {district}")
            else:
                print("无2位规则")
            
            # 显示1位规则
            print("\n===== 1位规则 =====")
            if 1 in rules_by_length:
                for prefix, district in rules_by_length[1]:
                    print(f"{prefix} -> {district}")
            else:
                print("无1位规则")
                
    # 关闭连接
    conn.close()
    print("\n数据库连接已关闭")
except sqlite3.Error as e:
    print(f"数据库操作错误: {str(e)}")
    if conn:
        conn.close()