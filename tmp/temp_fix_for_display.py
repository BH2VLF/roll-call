import sqlite3
from call_sign_province_mapper import call_sign_province_mapper

# 临时修复脚本：演示如何正确显示BH2VLF的省份信息

def demonstrate_fix():
    print("=== 演示BH2VLF呼号显示修复效果 ===")
    
    call_sign = 'BH2VLF'
    
    # 1. 识别省份
    recognition_result = call_sign_province_mapper.recognize_province_with_details(call_sign)
    recognized_province = recognition_result['province']
    print(f"识别的省份: {recognized_province}")
    
    # 2. 从数据库获取信息
    saved_province = '未知省份'  # 模拟从数据库获取的结果
    
    # 3. 修复前的逻辑
    original_province = saved_province if saved_province else recognized_province
    print(f"
修复前的结果:")
    print(f"数据库省份: '{saved_province}', 识别省份: '{recognized_province}', 最终使用: '{original_province}'")
    
    # 4. 修复后的逻辑
    fixed_province = saved_province if (saved_province and saved_province != '未知省份') else recognized_province
    print(f"
修复后的结果:")
    print(f"数据库省份: '{saved_province}', 识别省份: '{recognized_province}', 最终使用: '{fixed_province}'")
    
    print("
结论：修复后的逻辑会正确显示BH2VLF的省份为'辽宁省'，而不是'未知省份'")

if __name__ == '__main__':
    demonstrate_fix()
