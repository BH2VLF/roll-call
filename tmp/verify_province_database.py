import sqlite3

# 连接到call_sign_history.db数据库
conn = sqlite3.connect('call_sign_history.db')
cursor = conn.cursor()

# 检查chinese_call_sign_rules表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='chinese_call_sign_rules'")
table_exists = cursor.fetchone() is not None

if table_exists:
    print("✓ chinese_call_sign_rules表存在于call_sign_history.db数据库中")
    
    # 查询表中的规则数量
    cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules')
    rule_count = cursor.fetchone()[0]
    print(f"  表中包含 {rule_count} 条呼号规则")
    
    # 查询一些规则示例
    print("  规则示例:")
    cursor.execute('SELECT prefix, district FROM chinese_call_sign_rules LIMIT 10')
    examples = cursor.fetchall()
    for prefix, district in examples:
        print(f"    前缀 '{prefix}' -> 地区 '{district}'")
    
    # 测试呼号匹配功能
    print("\n✓ 测试呼号匹配功能:")
    test_calls = ['BH2VLF', 'BA1AA', 'BD2AA', 'BG3AA']
    for call_sign in test_calls:
        # 模拟呼号匹配逻辑
        matched_district = None
        
        # 尝试匹配不同长度的前缀
        max_prefix_len = min(3, len(call_sign))
        for i in range(max_prefix_len, 1, -1):
            prefix = call_sign[:i].upper()
            cursor.execute('SELECT district FROM chinese_call_sign_rules WHERE prefix = ?', (prefix,))
            result = cursor.fetchone()
            if result:
                matched_district = result[0]
                break
        
        # 如果没有匹配到更长的前缀，尝试匹配地区标识数字/字母
        if not matched_district and len(call_sign) >= 3:
            for i in range(2, min(5, len(call_sign))):
                char = call_sign[i].upper()
                cursor.execute('SELECT district FROM chinese_call_sign_rules WHERE prefix = ?', (char,))
                result = cursor.fetchone()
                if result:
                    matched_district = result[0]
                    break
        
        print(f"    呼号 '{call_sign}' -> 匹配到省份 '{matched_district if matched_district else '未匹配'}'")
else:
    print("✗ chinese_call_sign_rules表不存在于call_sign_history.db数据库中")

# 关闭数据库连接
conn.close()