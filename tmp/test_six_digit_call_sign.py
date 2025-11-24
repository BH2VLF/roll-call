import sqlite3
from call_sign_province_mapper import call_sign_province_mapper

# 测试5位和6位呼号
test_call_signs = [
    'BA1AA',  # 5位呼号
    'BH2VLQ', # 6位呼号（用户提供的例子）
    'BA1AAA', # 6位呼号
    'BH2VL'   # 5位呼号
]

print("测试呼号省份识别功能：")
print("=" * 50)

for call_sign in test_call_signs:
    try:
        # 直接调用识别方法
        province = call_sign_province_mapper.recognize_province(call_sign)
        print(f"呼号: {call_sign} ({len(call_sign)}位) -> 省份: {province}")
        
        # 提取第3-4位字符，看看是否有问题
        if len(call_sign) >= 4:
            region_code = call_sign[2:4].upper()
            print(f"  第3-4位字符: '{region_code}'")
            
            # 直接查询数据库验证
            conn = sqlite3.connect('call_sign_history.db')
            cursor = conn.cursor()
            cursor.execute("SELECT district FROM chinese_call_sign_rules WHERE prefix = ?", (region_code,))
            db_result = cursor.fetchone()
            conn.close()
            print(f"  数据库查询结果: {db_result[0] if db_result else '未找到'}")
        
    except Exception as e:
        print(f"处理呼号 {call_sign} 时出错: {str(e)}")
    print("-" * 50)