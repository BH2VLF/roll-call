import sqlite3

def test_modified_queries():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 测试修改后的查询（城市级别数据）
    cursor.execute("SELECT DISTINCT 省, 市, \"省/市/区\", 首字母 FROM qth_data WHERE 省 = ? AND 首字母 LIKE ? AND (\"省/市/区\" IS NULL OR \"省/市/区\" = '') LIMIT 5", ('辽宁省', '%lys%'))
    results = cursor.fetchall()
    print('修改后的查询结果（城市级别数据）:')
    for i, row in enumerate(results):
        print(f'{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: \"{row[2]}\", 首字母: {row[3]}')
    
    print('\n对比：查询区县数据的结果:')
    cursor.execute("SELECT DISTINCT 省, 市, \"省/市/区\", 首字母 FROM qth_data WHERE 省 = ? AND 首字母 LIKE ? AND \"省/市/区\" != '' LIMIT 10", ('辽宁省', '%lys%'))
    results2 = cursor.fetchall()
    for i, row in enumerate(results2):
        print(f'{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: \"{row[2]}\", 首字母: {row[3]}')
    
    conn.close()

if __name__ == "__main__":
    test_modified_queries()