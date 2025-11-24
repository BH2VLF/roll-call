import sqlite3

def test_space_logic():
    conn = sqlite3.connect('call_sign_history.db')
    cursor = conn.cursor()
    
    # 模拟用户输入"lys "（辽阳市拼音加空格）
    qth_text = "lys "
    print(f"模拟用户输入: '{qth_text}'")
    
    if ' ' in qth_text:
        print("=== 进入空格识别逻辑 ===")
        input_str = qth_text.lower()
        parts = input_str.split(' ', 1)
        city_part = parts[0].strip()
        district_part = parts[1].strip() if len(parts) > 1 else ''
        
        print(f"空格分隔: 城市部分='{city_part}', 区县部分='{district_part}'")
        
        if city_part:
            # 模拟当前省份为辽宁省
            current_province = "辽宁省"
            print(f"当前省份: '{current_province}'")
            
            # 使用当前查询逻辑
            cursor.execute("""
                SELECT DISTINCT 省, 市, 首字母 FROM qth_data 
                WHERE 首字母 LIKE ? AND 省 = ? AND 市 IS NOT NULL
                LIMIT 10
            """, (f'% {city_part} %', current_province))
            
            results = cursor.fetchall()
            print(f"查询结果数量: {len(results)}")
            
            for i, result in enumerate(results):
                print(f"结果{i+1}: 省={result[0]}, 市={result[1]}, 首字母='{result[2]}'")
    
    conn.close()

if __name__ == "__main__":
    test_space_logic()