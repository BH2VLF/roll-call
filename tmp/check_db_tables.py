import sqlite3

def check_database_tables():
    try:
        conn = sqlite3.connect('server/master_call_sign_library.db')
        cursor = conn.cursor()
        
        # 获取所有表名
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print('数据库中的表:')
        for table in tables:
            print(f'  {table[0]}')
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table[0]})")
            columns = cursor.fetchall()
            print(f'    表结构:')
            for col in columns:
                print(f'      {col[1]} ({col[2]})')
        
        conn.close()
    except Exception as e:
        print(f'错误: {e}')

if __name__ == '__main__':
    check_database_tables()