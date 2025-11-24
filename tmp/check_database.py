import sqlite3
import os

# 检查当前目录下的数据库文件
db_files = [f for f in os.listdir('.') if f.endswith('.db')]
print('当前目录下的数据库文件:', db_files)

# 检查所有数据库文件中的call_sign_library表
for db_file in db_files:
    try:
        print(f"\n检查数据库: {db_file}")
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # 检查表结构
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print(f'数据库中的表: {tables}')
        
        # 检查call_sign_library表
        if ('call_sign_library',) in tables:
            cursor.execute('SELECT COUNT(*) FROM call_sign_library')
            count = cursor.fetchone()[0]
            print(f'呼号库中的记录数量: {count}')
            
            if count > 0:
                cursor.execute('SELECT call_sign FROM call_sign_library LIMIT 10')
                call_signs = cursor.fetchall()
                print('前10个呼号:', [cs[0] for cs in call_signs])
        
        conn.close()
    except Exception as e:
        print(f'数据库 {db_file} 连接错误: {e}')