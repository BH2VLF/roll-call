import sqlite3

def test_btq_match():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 测试btq匹配
    cursor.execute('SELECT DISTINCT 省, 市, "省/市/区", 首字母 FROM qth_data WHERE 省 = ? AND 首字母 LIKE ? AND "省/市/区" != "" LIMIT 5', ('辽宁省', '%btq%'))
    results = cursor.fetchall()
    
    print('btq匹配结果:')
    for i, row in enumerate(results):
        print(f'{i+1}. 省: {row[0]}, 市: {row[1]}, 省/市/区: "{row[2]}", 首字母: {row[3]}')
    
    conn.close()

if __name__ == '__main__':
    test_btq_match()