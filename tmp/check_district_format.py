import sqlite3

def check_district_data():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 查看白塔区的数据
    cursor.execute('SELECT 省, 市, "省/市/区", 首字母 FROM qth_data WHERE "省/市/区" LIKE ? LIMIT 5', ('%白塔区%',))
    results = cursor.fetchall()
    print('白塔区数据:')
    for row in results:
        print(f'省: "{row[0]}", 市: "{row[1]}", 省/市/区: "{row[2]}", 首字母: "{row[3]}"')
    
    print('\n查看数据库中的区县字段格式:')
    cursor.execute('SELECT DISTINCT "省/市/区" FROM qth_data WHERE "省/市/区" IS NOT NULL AND "省/市/区" != "" LIMIT 10')
    results2 = cursor.fetchall()
    for row in results2:
        print(f'省/市/区字段: "{row[0]}"')
    
    conn.close()

if __name__ == "__main__":
    check_district_data()