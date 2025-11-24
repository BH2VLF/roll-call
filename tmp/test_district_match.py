import sqlite3

def test_district_matching():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 测试区县匹配查询
    print("测试区县匹配查询:")
    cursor.execute("""
        SELECT DISTINCT 省, 市, \"省/市/区\", 首字母 FROM qth_data 
        WHERE 省 = ? AND 市 = ? AND \"省/市/区\" IS NOT NULL AND \"省/市/区\" != ''
        AND (首字母 LIKE ? OR 首字母 LIKE ?)
        ORDER BY \"省/市/区\"
    """, ('辽宁省', '辽阳市', '%tzh%', 'tzh%'))
    
    results = cursor.fetchall()
    print(f"查询 'tzh' 的结果数量: {len(results)}")
    for i, row in enumerate(results):
        print(f"{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: \"{row[2]}\", 首字母: {row[3]}")
    
    print("\n测试 'ws' 匹配:")
    cursor.execute("""
        SELECT DISTINCT 省, 市, \"省/市/区\", 首字母 FROM qth_data 
        WHERE 省 = ? AND 市 = ? AND \"省/市/区\" IS NOT NULL AND \"省/市/区\" != ''
        AND (首字母 LIKE ? OR 首字母 LIKE ?)
        ORDER BY \"省/市/区\"
    """, ('辽宁省', '辽阳市', '%ws%', 'ws%'))
    
    results2 = cursor.fetchall()
    print(f"查询 'ws' 的结果数量: {len(results2)}")
    for i, row in enumerate(results2):
        print(f"{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: \"{row[2]}\", 首字母: {row[3]}")
    
    print("\n测试 'gcl' 匹配:")
    cursor.execute("""
        SELECT DISTINCT 省, 市, \"省/市/区\", 首字母 FROM qth_data 
        WHERE 省 = ? AND 市 = ? AND \"省/市/区\" IS NOT NULL AND \"省/市/区\" != ''
        AND (首字母 LIKE ? OR 首字母 LIKE ?)
        ORDER BY \"省/市/区\"
    """, ('辽宁省', '辽阳市', '%gcl%', 'gcl%'))
    
    results3 = cursor.fetchall()
    print(f"查询 'gcl' 的结果数量: {len(results3)}")
    for i, row in enumerate(results3):
        print(f"{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: \"{row[2]}\", 首字母: {row[3]}")
    
    conn.close()

if __name__ == "__main__":
    test_district_matching()