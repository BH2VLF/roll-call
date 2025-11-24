import sqlite3
import os

def check_database_structure():
    print("=== 检查数据库结构 ===\n")
    
    # 检查主数据库
    print("1. 主数据库 (master_call_sign_library.db):")
    if os.path.exists('master_call_sign_library.db'):
        conn = sqlite3.connect('master_call_sign_library.db')
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"   表数量: {len(tables)}")
        
        for table in tables:
            table_name = table[0]
            print(f"   - 表名: {table_name}")
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print(f"     字段:")
            for col in columns:
                print(f"       {col[1]} ({col[2]})")
        
        conn.close()
    else:
        print("   数据库不存在")
    
    print("\n2. 历史数据库 (call_sign_history.db):")
    if os.path.exists('call_sign_history.db'):
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"   表数量: {len(tables)}")
        
        for table in tables:
            table_name = table[0]
            print(f"   - 表名: {table_name}")
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            print(f"     字段:")
            for col in columns:
                print(f"       {col[1]} ({col[2]})")
        
        conn.close()
    else:
        print("   数据库不存在")
    
    print("\n3. 检查手机点名记录表:")
    if os.path.exists('call_sign_history.db'):
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        
        # 检查mobile_roll_call_records表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='mobile_roll_call_records';")
        table_exists = cursor.fetchone()
        
        if table_exists:
            print("   ✓ mobile_roll_call_records表存在")
            
            # 检查表结构
            cursor.execute("PRAGMA table_info(mobile_roll_call_records);")
            columns = cursor.fetchall()
            print("   当前字段结构:")
            for col in columns:
                print(f"       {col[1]} ({col[2]})")
                
            # 检查是否有数据
            cursor.execute("SELECT COUNT(*) FROM mobile_roll_call_records;")
            count = cursor.fetchone()[0]
            print(f"   记录数量: {count}")
        else:
            print("   ✗ mobile_roll_call_records表不存在")
        
        conn.close()
    else:
        print("   历史数据库不存在")

if __name__ == "__main__":
    check_database_structure()