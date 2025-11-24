import sqlite3

# 检查 server 目录下的数据库
conn = sqlite3.connect('server/master_call_sign_library.db')
cursor = conn.cursor()

# 检查表是否存在
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='call_sign_library'")
table_exists = cursor.fetchone()

if table_exists:
    print("call_sign_library 表存在")
    
    # 检查记录数
    cursor.execute('SELECT COUNT(*) FROM call_sign_library')
    count = cursor.fetchone()[0]
    print(f'call_sign_library 表记录数: {count}')
    
    # 检查表结构
    cursor.execute('PRAGMA table_info(call_sign_library)')
    columns = cursor.fetchall()
    print('表结构:')
    for col in columns:
        print(col)
        
    # 检查前几条记录
    cursor.execute('SELECT * FROM call_sign_library LIMIT 5')
    records = cursor.fetchall()
    print('前5条记录:')
    for record in records:
        print(record)
else:
    print("call_sign_library 表不存在")

conn.close()