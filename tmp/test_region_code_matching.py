import sqlite3
from chinese_call_sign_database import ChineseCallSignDatabase

# 创建数据库实例
print("连接到call_sign_history.db数据库...")
db = ChineseCallSignDatabase('call_sign_history.db')
print("数据库连接成功")

# 测试呼号列表
# 我们将测试从第3-4位字符（索引2-3）进行匹配的情况
test_calls = [
    # 标准格式测试
    'BH2VLF',  # 第3-4位: '2V'
    'BA1AA',   # 第3-4位: '1A'
    'BD2AA',   # 第3-4位: '2A'
    'BG3AA',   # 第3-4位: '3A'
    'BI4AA',   # 第3-4位: '4A'
    'BD5AA',   # 第3-4位: '5A'
    
    # 较短呼号测试（应该使用单个字符匹配）
    'BA1',     # 长度为3，应该匹配第3位字符
    
    # 长呼号测试
    'BH2VLF123',  # 第3-4位: '2V'
    
    # 非标准格式测试
    'K1ABC',   # 非中国呼号，不应匹配
    'ABC',     # 长度不足，不应匹配
    ''         # 空字符串，不应匹配
]

print("\n=== 测试呼号第3-4位匹配功能 ===")
print(f"共测试 {len(test_calls)} 个呼号\n")

# 遍历测试呼号
for call_sign in test_calls:
    # 获取呼号信息
    info = db.get_call_sign_info(call_sign)
    
    # 打印结果
    print(f"呼号: '{call_sign}'")
    print(f"  第3-4位字符: '{call_sign[2:4] if len(call_sign) >= 4 else 'N/A'}'")
    if info:
        print(f"  匹配结果: {info['district']}")
        print(f"  匹配前缀: {info['prefix']}")
        print(f"  区域: {info['region']}")
        print(f"  呼号类型: {info['call_sign_type']}")
    else:
        print("  匹配结果: 未匹配到地区信息")
    print()

print("=== 测试完成 ===")

# 检查数据库中的部分2位代码规则
try:
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 查询一些2位代码规则
    print("\n=== 数据库中的部分2位代码规则 ===")
    cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 LIMIT 10")
    two_digit_rules = cursor.fetchall()
    
    if two_digit_rules:
        for prefix, district in two_digit_rules:
            print(f"前缀: '{prefix}' -> 地区: '{district}'")
    else:
        print("未找到2位代码规则")
    
    conn.close()
except Exception as e:
    print(f"查询数据库失败: {str(e)}")