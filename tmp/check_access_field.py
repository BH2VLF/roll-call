import sqlite3

def check_access_field():
    try:
        conn = sqlite3.connect('server/master_call_sign_library.db')
        cursor = conn.cursor()
        
        # 检查呼号表字段
        cursor.execute("PRAGMA table_info(call_sign_library)")
        columns = cursor.fetchall()
        print('呼号表字段:')
        for col in columns:
            print(f'  {col[1]} ({col[2]})')
        
        # 检查是否有接入方式字段
        access_fields = [col[1] for col in columns if 'access' in col[1].lower() or '接入' in col[1].lower() or 'method' in col[1].lower()]
        print(f'\n接入方式相关字段: {access_fields}')
        
        # 如果有接入方式字段，查看示例值
        if access_fields:
            for field in access_fields:
                cursor.execute(f"SELECT DISTINCT {field} FROM call_sign_library WHERE {field} IS NOT NULL AND {field} != '' LIMIT 10")
                results = cursor.fetchall()
                print(f'{field} 示例: {[r[0] for r in results]}')
        else:
            print('没有找到接入方式字段，需要添加')
        
        conn.close()
        
    except Exception as e:
        print(f"数据库查询错误: {e}")

if __name__ == "__main__":
    check_access_field()