import sqlite3
import requests
import sys

def check_database():
    """检查数据库中的设备数据"""
    try:
        conn = sqlite3.connect('master_call_sign_library.db')
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("数据库中的表:", tables)
        
        # 检查walkie_talkies表是否存在
        if ('walkie_talkies',) in tables:
            cursor.execute("SELECT * FROM walkie_talkies LIMIT 10")
            equipment_data = cursor.fetchall()
            print("设备表中的数据:", equipment_data)
            
            cursor.execute("SELECT COUNT(*) FROM walkie_talkies")
            count = cursor.fetchone()[0]
            print(f"设备表中的记录数: {count}")
        else:
            print("walkie_talkies表不存在")
        
        conn.close()
        return True
    except Exception as e:
        print(f"检查数据库时出错: {e}")
        return False

def check_api():
    """检查设备API"""
    try:
        response = requests.get('http://127.0.0.1:4567/api/equipment?password=admin123', timeout=10)
        print(f"API响应状态码: {response.status_code}")
        print(f"API响应内容: {response.text}")
        return True
    except Exception as e:
        print(f"检查API时出错: {e}")
        return False

if __name__ == "__main__":
    print("=== 检查数据库 ===")
    db_ok = check_database()
    
    print("\n=== 检查API ===")
    api_ok = check_api()
    
    if db_ok and api_ok:
        print("\n检查完成")
    else:
        print("\n检查发现问题")