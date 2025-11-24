#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试修改后的呼号省份识别功能（仅使用第3、4位判断）
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from call_sign_province_mapper import CallSignProvinceMapper


def test_recognize_province():
    """
    测试修改后的recognize_province方法
    """
    # 测试用例集合
    test_cases = [
        # 黑龙江省相关测试用例
        ('BN2AA', '黑龙江省', 'BN2AA的第3-4位是2A，应该匹配黑龙江省'),
        ('BD2AA', '黑龙江省', 'BD2AA的第3-4位是2A，应该匹配黑龙江省'),
        
        # 辽宁省相关测试用例
        ('BH2VLF', '辽宁省', 'BH2VLF的第3-4位是2V，应该匹配辽宁省'),
        ('BG2XYZ', '河北省', 'BG2XYZ的第3-4位是2X，应该匹配河北省'),
        ('BA7DEMO', '辽宁省', 'BA7DEMO的第3-4位是7D，应该匹配辽宁省'),
        
        # 内蒙古自治区相关测试用例
        ('BD3TEST', '内蒙古自治区', 'BD3TEST的第3-4位是3T，应该匹配内蒙古自治区'),
        
        # 其他测试用例
        ('B123', '', '呼号过短，应返回空字符串'),
        ('AB2AA', '', '不是以B开头的呼号，应返回空字符串'),
        ('', '', '空呼号，应返回空字符串'),
        ('BC9999', '', '没有匹配的两位代码，应返回空字符串')
    ]
    
    # 运行测试用例
    print("开始测试修改后的呼号省份识别功能（仅使用第3、4位判断）...\n")
    
    pass_count = 0
    fail_count = 0
    
    for call_sign, expected_province, description in test_cases:
        result = CallSignProvinceMapper.recognize_province(call_sign)
        
        print(f"呼号: {call_sign}")
        print(f"描述: {description}")
        print(f"实际结果: {result}")
        print(f"预期结果: {expected_province}")
        
        if result == expected_province:
            print("测试结果: 通过 ✓")
            pass_count += 1
        else:
            print("测试结果: 失败 ✗")
            fail_count += 1
        
        print("-" * 50)
    
    # 打印测试摘要
    total_count = pass_count + fail_count
    print(f"测试摘要: 通过 {pass_count}/{total_count}, 失败 {fail_count}/{total_count}")
    
    # 验证重点关注的BN2AA呼号
    bn2aa_result = CallSignProvinceMapper.recognize_province('BN2AA')
    print(f"\n特别验证: BN2AA的识别结果为 '{bn2aa_result}'")
    if bn2aa_result == '黑龙江省':
        print("✓ BN2AA现在正确识别为黑龙江省！")
    else:
        print("✗ BN2AA识别错误！")
    

if __name__ == "__main__":
    test_recognize_province()