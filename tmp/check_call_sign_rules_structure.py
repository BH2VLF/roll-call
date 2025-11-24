import sqlite3
import os

# 数据库文件路径
db_path = 'call_sign_history.db'

# 检查数据库文件是否存在
if not os.path.exists(db_path):
    print(f"错误: 数据库文件 {db_path} 不存在")
    exit(1)

try:
    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查chinese_call_sign_rules表是否存在
    cursor.execute("""SELECT name FROM sqlite_master WHERE type='table' AND name='chinese_call_sign_rules';""")
    table_exists = cursor.fetchone()
    
    if not table_exists:
        print("错误: chinese_call_sign_rules表不存在")
        conn.close()
        exit(1)
    
    # 查看表结构
    print("chinese_call_sign_rules表结构:")
    cursor.execute("""PRAGMA table_info(chinese_call_sign_rules);""")
    columns = cursor.fetchall()
    
    for col in columns:
        print(f"字段索引: {col[0]}, 字段名: {col[1]}, 类型: {col[2]}")
    
    # 查询前10条记录，展示字段内容
    print("\n前10条规则记录:")
    cursor.execute("""SELECT * FROM chinese_call_sign_rules LIMIT 10;""")
    records = cursor.fetchall()
    
    # 打印字段名
    col_names = [col[1] for col in columns]
    print("|" + "|".join([name.ljust(15) for name in col_names]) + "|")
    print("|" + "|" + "|" + "".join(["-"*15 + "|"]*(len(col_names)-2)))
    
    # 打印记录
    for record in records:
        formatted_record = [str(field).ljust(15) for field in record]
        print("|" + "|".join(formatted_record) + "|")
    
    # 分析1位和2位规则
    print("\n1位前缀规则统计:")
    cursor.execute("""SELECT LENGTH(prefix) as len, COUNT(*) as count FROM chinese_call_sign_rules GROUP BY len;""")
    length_stats = cursor.fetchall()
    
    for stat in length_stats:
        print(f"长度为{stat[0]}的前缀规则数量: {stat[1]}")
    
    # 查看2位前缀规则的具体示例
    print("\n2位前缀规则示例 (与呼号3-4位字段对应):")
    cursor.execute("""SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix)=2 LIMIT 10;""")
    two_char_rules = cursor.fetchall()
    
    for rule in two_char_rules:
        print(f"前缀 '{rule[0]}' 对应地区: {rule[1]}")
    
    # 查看1位前缀规则的具体示例
    print("\n1位前缀规则示例:")
    cursor.execute("""SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix)=1 LIMIT 10;""")
    one_char_rules = cursor.fetchall()
    
    for rule in one_char_rules:
        print(f"前缀 '{rule[0]}' 对应地区: {rule[1]}")
    
    # 解释呼号匹配逻辑
    print("\n呼号匹配逻辑说明:")
    print("1. 数据库中的prefix字段存储呼号前缀规则")
    print("2. 2位前缀规则对应呼号的第3-4位字符")
    print("3. 1位前缀规则对应呼号的第3位字符")
    print("4. 系统优先匹配2位前缀，其次是1位前缀")
    print("5. 例如: BH2VLF中，第3-4位是'2V'，系统会查找对应的规则")
    
finally:
    # 关闭数据库连接
    if conn:
        conn.close()