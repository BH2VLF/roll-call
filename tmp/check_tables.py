import sqlite3

def check_tables(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取所有表名
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    conn.close()
    return [table[0] for table in tables]

if __name__ == "__main__":
    db_path = "server/master_call_sign_library.db"
    tables = check_tables(db_path)
    print(f"数据库中的表: {tables}")