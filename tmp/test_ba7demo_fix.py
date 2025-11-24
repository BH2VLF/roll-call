#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试呼号BA7DEMO的省份识别结果
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from call_sign_province_mapper import CallSignProvinceMapper


def test_ba7demo_recognition():
    """
    专门测试BA7DEMO呼号的省份识别结果
    """
    print("开始测试呼号省份识别功能修改后的效果...\n")
    
    # 重点测试用例：BA7DEMO
    call_sign = 'BA7DEMO'
    result = CallSignProvinceMapper.recognize_province(call_sign)
    two_digit_code = call_sign[2:4].upper()
    
    print(f"呼号: {call_sign}")
    print(f"提取的两位代码: {two_digit_code}")
    print(f"识别结果: {result}")
    
    # 验证结果是否正确（应该是福建省）
    if result == '福建省':
        print("测试结果: 通过 ✓ BA7DEMO现在正确识别为福建省")
    else:
        print(f"测试结果: 失败 ✗ BA7DEMO识别错误，应该是福建省")
    
    print("\n--- 其他相关测试用例 ---\n")
    
    # 其他相关测试用例
    test_cases = [
        ('BN2AA', '黑龙江省', '检查2A代码（黑龙江省）'),
        ('BG2XYZ', '河北省', '检查2X代码（河北省）'),
        ('BD3TEST', '内蒙古自治区', '检查3T代码（内蒙古自治区）'),
        ('BH2VLF', '辽宁省', '检查2V代码（辽宁省）')
    ]
    
    for cs, expected, desc in test_cases:
        res = CallSignProvinceMapper.recognize_province(cs)
        two_digit = cs[2:4].upper()
        
        print(f"呼号: {cs}")
        print(f"描述: {desc}")
        print(f"提取的两位代码: {two_digit}")
        print(f"识别结果: {res}")
        print(f"预期结果: {expected}")
        
        if res == expected:
            print("测试结果: 通过 ✓")
        else:
            print("测试结果: 失败 ✗")
        
        print("-" * 50)
    
    # 显示完整的两位代码映射表中的7D条目
    print("\n--- 验证two_digit_code_map中的7D配置 ---\n")
    if '7D' in CallSignProvinceMapper.two_digit_code_map:
        print(f"two_digit_code_map['7D'] = {CallSignProvinceMapper.two_digit_code_map['7D']}")
    else:
        print("two_digit_code_map中未找到7D配置")


if __name__ == "__main__":
    test_ba7demo_recognition()