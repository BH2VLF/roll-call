import sqlite3

# 检查设备表结构
conn = sqlite3.connect('server/master_call_sign_library.db')
cursor = conn.cursor()

# 检查表结构
cursor.execute('PRAGMA table_info(walkie_talkies)')
columns = cursor.fetchall()
print('walkie_talkies 表结构:')
for col in columns:
    print(f'列名: {col[1]}, 类型: {col[2]}, 主键: {col[5]}')

# 检查前几条记录
cursor.execute('SELECT * FROM walkie_talkies LIMIT 5')
records = cursor.fetchall()
print('\n前5条设备记录:')
for record in records:
    print(record)

conn.close()