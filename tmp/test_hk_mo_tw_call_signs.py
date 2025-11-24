#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试港澳台特殊呼号匹配规则
"""

from call_sign_province_mapper import CallSignProvinceMapper

def test_special_call_signs():
    """测试港澳台特殊呼号匹配规则"""
    # 测试台湾省呼号
    taiwan_call_signs = ['BM1ABC', 'BN2XYZ', 'BO3DEF', 'BP4GHI', 'BQ5JKL', 'BU6MNO', 'BV7PQR', 'BW8STU', 'BX9VWX']
    
    # 测试香港呼号
    hk_call_signs = ['VS6ABC', 'VR2XYZ']
    
    # 测试澳门呼号
    mo_call_signs = ['XX9ABC']
    
    # 测试其他呼号（对照组）
    other_call_signs = ['BH1ABC', 'BA4DEF', 'BD7GHI']
    
    print("===== 测试台湾省呼号 =====")
    for call_sign in taiwan_call_signs:
        province = CallSignProvinceMapper.recognize_province(call_sign)
        details = CallSignProvinceMapper.recognize_province_with_details(call_sign)
        print(f"呼号: {call_sign}, 省份: {province}, 匹配类型: {details['match_type']}")
    
    print("\n===== 测试香港呼号 =====")
    for call_sign in hk_call_signs:
        province = CallSignProvinceMapper.recognize_province(call_sign)
        details = CallSignProvinceMapper.recognize_province_with_details(call_sign)
        print(f"呼号: {call_sign}, 省份: {province}, 匹配类型: {details['match_type']}")
    
    print("\n===== 测试澳门呼号 =====")
    for call_sign in mo_call_signs:
        province = CallSignProvinceMapper.recognize_province(call_sign)
        details = CallSignProvinceMapper.recognize_province_with_details(call_sign)
        print(f"呼号: {call_sign}, 省份: {province}, 匹配类型: {details['match_type']}")
    
    print("\n===== 测试其他呼号（对照组） =====")
    for call_sign in other_call_signs:
        province = CallSignProvinceMapper.recognize_province(call_sign)
        details = CallSignProvinceMapper.recognize_province_with_details(call_sign)
        print(f"呼号: {call_sign}, 省份: {province}, 匹配类型: {details['match_type']}")

if __name__ == "__main__":
    test_special_call_signs()