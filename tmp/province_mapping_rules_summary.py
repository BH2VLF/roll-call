import sqlite3

# 连接数据库
conn = sqlite3.connect('call_sign_history.db')
cursor = conn.cursor()

print("=== 省份匹配数据库规则概览 ===")
print()

# 查询表结构信息
print("1. chinese_call_sign_rules表结构:")
cursor.execute("PRAGMA table_info(chinese_call_sign_rules)")
columns = cursor.fetchall()
for col in columns:
    print(f"   - {col[1]} ({col[2]})")
print()

# 查询规则总数
print("2. 规则数量统计:")
cursor.execute("SELECT COUNT(*) FROM chinese_call_sign_rules")
count = cursor.fetchone()[0]
print(f"   总规则数: {count}")

# 按地区分组统计规则数量
print("   按地区分组统计:")
cursor.execute("SELECT district, COUNT(*) as count FROM chinese_call_sign_rules GROUP BY district ORDER BY count DESC")
district_counts = cursor.fetchall()
for district, count in district_counts[:10]:  # 只显示前10个
    print(f"   - {district}: {count}条规则")
if len(district_counts) > 10:
    print(f"   ... 还有{len(district_counts)-10}个地区未显示")
print()

# 查询关键匹配规则类型
print("3. 关键匹配规则类型:")

# 1-2位前缀规则（港澳台呼号识别）
cursor.execute("SELECT DISTINCT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 LIMIT 10")
two_char_rules = cursor.fetchall()
print("   1-2位前缀规则（港澳台呼号识别）示例:")
for prefix, district in two_char_rules:
    print(f"   - 前缀 '{prefix}' -> 地区 '{district}'")
print()

# 北京呼号规则（第3位为1）
cursor.execute("SELECT DISTINCT prefix, district FROM chinese_call_sign_rules WHERE prefix = '1' OR prefix LIKE 'B%'")
beijing_rules = cursor.fetchall()
print("   北京呼号规则:")
for prefix, district in beijing_rules[:5]:  # 只显示前5个
    print(f"   - 前缀 '{prefix}' -> 地区 '{district}'")
print()

# 第3-4位字符规则（全国各省呼号识别）
cursor.execute("SELECT DISTINCT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2 AND prefix NOT LIKE 'B%' LIMIT 10")
region_code_rules = cursor.fetchall()
print("   第3-4位字符规则（全国各省呼号识别）示例:")
for prefix, district in region_code_rules:
    print(f"   - 前缀 '{prefix}' -> 地区 '{district}'")
print()

# 单个字符规则（补充匹配）
cursor.execute("SELECT DISTINCT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix NOT LIKE 'B%' LIMIT 10")
single_char_rules = cursor.fetchall()
print("   单个字符规则（补充匹配）示例:")
for prefix, district in single_char_rules:
    print(f"   - 前缀 '{prefix}' -> 地区 '{district}'")
print()

# 关闭数据库连接
conn.close()