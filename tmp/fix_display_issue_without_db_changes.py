import tkinter as tk
from tkinter import messagebox
import sqlite3
import os

# 此脚本用于修复BH2VLF呼号显示为'未知省'的问题
# 不修改数据库，而是通过提供一个临时的解决方案来演示问题和修复方法

def analyze_and_fix_display_issue():
    print("=== BH2VLF呼号显示问题分析与修复（不修改数据库）===")
    
    # 1. 分析问题根源
    print("\n1. 问题根源分析:")
    print("根据代码分析，问题出在roll_call_app.py的on_call_sign_change方法中:")
    print("- 当从call_sign_library表中查询到记录时，系统会优先使用数据库中的省份信息")
    print("- 即使数据库中的省份信息是'未知省份'，也会优先使用它")
    print("- 这导致即使系统能够正确识别BH2VLF的省份为'辽宁省'，但显示的仍然是数据库中的'未知省份'")
    
    # 2. 查看当前数据状态
    print("\n2. 当前数据状态:")
    conn = None
    try:
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        
        # 查询BH2VLF的当前记录
        cursor.execute("SELECT call_sign, qth, province FROM call_sign_library WHERE call_sign = ?", ('BH2VLF',))
        result = cursor.fetchone()
        if result:
            call_sign, qth, saved_province = result
            print(f"BH2VLF在call_sign_library表中的记录:")
            print(f"  呼号: {call_sign}")
            print(f"  QTH: {qth}")
            print(f"  省份: {saved_province}")
        else:
            print("在call_sign_library表中未找到BH2VLF的记录")
        
        # 查询2V代码对应的省份规则
        cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?", ('2V',))
        result = cursor.fetchone()
        if result:
            prefix, district = result
            print(f"\n代码2V对应的省份规则:")
            print(f"  前缀: {prefix}")
            print(f"  地区: {district}")
        
    except sqlite3.Error as e:
        print(f"数据库查询错误: {str(e)}")
    finally:
        if conn:
            conn.close()
    
    # 3. 提供修复方案
    print("\n3. 修复方案:")
    print("我们可以通过修改roll_call_app.py中的on_call_sign_change方法来解决这个问题，")
    print("让系统在数据库中的省份信息为'未知省份'时，也使用自动识别的省份信息。")
    print("\n修改建议:")
    print("在on_call_sign_change方法中，将：")
    print("province_to_use = saved_province if saved_province else recognized_province")
    print("修改为：")
    print("province_to_use = saved_province if (saved_province and saved_province != '未知省份') else recognized_province")
    
    # 4. 创建临时修复脚本
    create_temp_fix_script()
    
    print("\n=== 分析完成 ===")
    print("请根据上述分析和建议修改roll_call_app.py文件，修复BH2VLF呼号显示为'未知省'的问题。")


def create_temp_fix_script():
    """创建一个临时修复脚本，用于演示修复效果"""
    fix_script_path = 'temp_fix_for_display.py'
    
    fix_script_content = """import sqlite3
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
    print(f"\n修复前的结果:")
    print(f"数据库省份: '{saved_province}', 识别省份: '{recognized_province}', 最终使用: '{original_province}'")
    
    # 4. 修复后的逻辑
    fixed_province = saved_province if (saved_province and saved_province != '未知省份') else recognized_province
    print(f"\n修复后的结果:")
    print(f"数据库省份: '{saved_province}', 识别省份: '{recognized_province}', 最终使用: '{fixed_province}'")
    
    print("\n结论：修复后的逻辑会正确显示BH2VLF的省份为'辽宁省'，而不是'未知省份'")

if __name__ == '__main__':
    demonstrate_fix()
"""
    
    with open(fix_script_path, 'w', encoding='utf-8') as f:
        f.write(fix_script_content)
    
    print(f"\n已创建临时修复演示脚本: {fix_script_path}")
    print("运行此脚本可以查看修复效果的对比。")


if __name__ == '__main__':
    analyze_and_fix_display_issue()