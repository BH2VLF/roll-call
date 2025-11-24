import sqlite3

def debug_query():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 测试当前查询逻辑
    city_part = "lys"
    current_province = "辽宁省"
    
    print(f"=== 测试当前查询逻辑 ===")
    print(f"查询条件: 省份='{current_province}', 城市拼音='{city_part}'")
    print(f"SQL查询: SELECT DISTINCT 省, 市, 首字母 FROM qth_data WHERE 首字母 LIKE '% {city_part} %' AND 省 = ?")
    
    cursor.execute("""
        SELECT DISTINCT 省, 市, 首字母 FROM qth_data 
        WHERE 首字母 LIKE ? AND 省 = ? AND 市 IS NOT NULL
    """, (f'% {city_part} %', current_province))
    
    results = cursor.fetchall()
    print(f"匹配结果数量: {len(results)}")
    
    for i, result in enumerate(results):
        print(f"结果{i+1}: 省={result[0]}, 市={result[1]}, 首字母='{result[2]}'")
    
    # 检查朝阳市的记录
    print(f"\n=== 检查朝阳市的记录 ===")
    cursor.execute('SELECT DISTINCT 省, 市, 首字母 FROM qth_data WHERE 市 = "朝阳市"')
    chaoyang_results = cursor.fetchall()
    
    for result in chaoyang_results:
        print(f"朝阳市记录: 首字母='{result[2]}'")
        if ' lys ' in result[2]:
            print(f"  -> 包含 ' lys '")
        else:
            print(f"  -> 不包含 ' lys '")
    
    # 检查辽阳市的记录
    print(f"\n=== 检查辽阳市的记录 ===")
    cursor.execute('SELECT DISTINCT 省, 市, 首字母 FROM qth_data WHERE 市 = "辽阳市"')
    liaoyang_results = cursor.fetchall()
    
    for result in liaoyang_results:
        print(f"辽阳市记录: 首字母='{result[2]}'")
        if ' lys ' in result[2]:
            print(f"  -> 包含 ' lys '")
        else:
            print(f"  -> 不包含 ' lys '")
    
    conn.close()

if __name__ == "__main__":
    debug_query()