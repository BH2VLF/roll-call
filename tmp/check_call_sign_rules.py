import sqlite3

# 连接数据库
conn = sqlite3.connect('call_sign_history.db')
cursor = conn.cursor()

print("chinese_call_sign_rules表中的所有规则数据：")
print("=" * 80)
print("{:<10} {:<20} {:<15} {:<15} {:<30}".format("前缀", "地区", "区域", "呼号类型", "描述"))
print("=" * 80)

# 查询所有规则数据
cursor.execute("SELECT prefix, district, region, call_sign_type, description FROM chinese_call_sign_rules")
rows = cursor.fetchall()

for row in rows:
    prefix, district, region, call_sign_type, description = row
    print("{:<10} {:<20} {:<15} {:<15} {:<30}".format(
        prefix or "None", 
        district or "None", 
        region or "None", 
        call_sign_type or "None", 
        description or "None"
    ))

# 特别查询港澳台相关的前缀
print("\n港澳台相关前缀查询：")
print("=" * 80)
cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix IN ('BV', 'BX', 'BY')")
rows = cursor.fetchall()

if rows:
    for row in rows:
        print(f"前缀: {row[0]}, 地区: {row[1]}")
else:
    print("未找到港澳台相关的前缀规则")

# 查询大陆常见地区代码
print("\n大陆常见地区代码查询：")
print("=" * 80)
common_codes = ['1A', '2V', 'N2']
for code in common_codes:
    cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?", (code,))
    row = cursor.fetchone()
    if row:
        print(f"代码: {row[0]}, 地区: {row[1]}")
    else:
        print(f"代码: {code}, 未找到对应地区")

# 关闭数据库连接
conn.close()