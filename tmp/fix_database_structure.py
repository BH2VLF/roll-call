import sqlite3

# 连接到call_sign_history.db数据库
conn = sqlite3.connect('call_sign_history.db')
cursor = conn.cursor()

# 查看chinese_call_sign_rules表的结构
print("查看chinese_call_sign_rules表结构:")
cursor.execute("PRAGMA table_info(chinese_call_sign_rules)")
table_info = cursor.fetchall()

for column in table_info:
    print(f"  {column[1]} ({column[2]}) - {'NOT NULL' if column[3] else ''}")

# 检查是否存在缺失的列
required_columns = ['id', 'prefix', 'district', 'region', 'call_sign_type', 'description']
existing_columns = [column[1] for column in table_info]
missing_columns = [col for col in required_columns if col not in existing_columns]

print(f"\n缺失的列: {missing_columns}")

# 添加缺失的列
for col in missing_columns:
    try:
        if col == 'region':
            cursor.execute("ALTER TABLE chinese_call_sign_rules ADD COLUMN region TEXT")
        elif col == 'call_sign_type':
            cursor.execute("ALTER TABLE chinese_call_sign_rules ADD COLUMN call_sign_type TEXT")
        elif col == 'description':
            cursor.execute("ALTER TABLE chinese_call_sign_rules ADD COLUMN description TEXT")
        print(f"  成功添加列: {col}")
    except sqlite3.Error as e:
        print(f"  添加列 {col} 失败: {str(e)}")

# 提交更改
conn.commit()

# 再次查看表结构以确认更改
print("\n更新后的表结构:")
cursor.execute("PRAGMA table_info(chinese_call_sign_rules)")
updated_table_info = cursor.fetchall()

for column in updated_table_info:
    print(f"  {column[1]} ({column[2]}) - {'NOT NULL' if column[3] else ''}")

# 关闭数据库连接
conn.close()

print("\n表结构修复完成")