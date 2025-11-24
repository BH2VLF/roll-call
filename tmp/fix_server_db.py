import sqlite3
import os

def fix_server_database():
    """修复server目录下的数据库表结构"""
    db_path = 'server/master_call_sign_library.db'
    
    if not os.path.exists(db_path):
        print('数据库文件不存在')
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 备份现有数据
        cursor.execute("SELECT brand, model FROM walkie_talkies")
        old_data = cursor.fetchall()
        print(f'找到 {len(old_data)} 条设备记录')
        
        # 删除旧表
        cursor.execute("DROP TABLE walkie_talkies")
        
        # 创建新表（包含id列）
        cursor.execute('''
            CREATE TABLE walkie_talkies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 重新插入数据
        for brand, model in old_data:
            cursor.execute('INSERT INTO walkie_talkies (brand, model) VALUES (?, ?)', (brand, model))
        
        conn.commit()
        print('数据库表结构修复完成')
        
        # 验证修复结果
        cursor.execute('PRAGMA table_info(walkie_talkies)')
        columns = cursor.fetchall()
        print('修复后的表结构:')
        for col in columns:
            print(f'  列名: {col[1]}, 类型: {col[2]}')
        
        conn.close()
        
    except Exception as e:
        print(f'修复数据库时出错: {e}')

if __name__ == '__main__':
    fix_server_database()