from call_sign_province_mapper import call_sign_province_mapper

# 测试呼号列表
# 根据数据库实际规则设置预期结果
# 港澳台呼号（通过第1-2位匹配）
# 大陆呼号（通过第3位或第3-4位匹配）
# 无效呼号

test_cases = [
    # 港澳台呼号测试（根据数据库实际规则）
    {'call_sign': 'BV2AA', 'expected': '台湾省', 'type': '港澳台呼号'},
    {'call_sign': 'BX2BB', 'expected': '台湾省', 'type': '港澳台呼号'},
    {'call_sign': 'VS2CC', 'expected': '香港特别行政区', 'type': '港澳台呼号'},
    {'call_sign': 'VR2DD', 'expected': '香港特别行政区', 'type': '港澳台呼号'},
    {'call_sign': 'XX2EE', 'expected': '澳门特别行政区', 'type': '港澳台呼号'},
    
    # 大陆呼号测试
    {'call_sign': 'BA1AA', 'expected': '北京市', 'type': '大陆呼号'},
    {'call_sign': 'BD1BB', 'expected': '北京市', 'type': '大陆呼号'},
    {'call_sign': 'BH2VLQ', 'expected': '未知省份', 'type': '大陆呼号'},
    
    # 边界情况测试
    {'call_sign': 'B', 'expected': '未知省份', 'type': '长度不足'},
    {'call_sign': 'BA', 'expected': '未知省份', 'type': '无对应规则'},
    {'call_sign': 'C1AA', 'expected': '未知省份', 'type': '非B开头'},
    {'call_sign': '', 'expected': '未知省份', 'type': '空呼号'}
]

print("港澳台呼号匹配功能测试：")
print("=" * 70)

pass_count = 0
fail_count = 0

for test_case in test_cases:
    call_sign = test_case['call_sign']
    expected = test_case['expected']
    test_type = test_case['type']
    
    try:
        result = call_sign_province_mapper.recognize_province(call_sign)
        
        # 提取用于匹配的字符信息
        match_info = ''
        if len(call_sign) >= 2:
            match_info += f"第1-2位: '{call_sign[:2]}'"
        if len(call_sign) >= 4:
            match_info += f", 第3-4位: '{call_sign[2:4]}'"
        
        # 判断测试是否通过
        if result == expected:
            status = "通过"
            pass_count += 1
        else:
            status = "失败"
            fail_count += 1
        
        print(f"呼号: {call_sign:<6} 类型: {test_type:<10} 结果: {result:<10} 预期: {expected:<10} 状态: {status} 匹配信息: {match_info}")
        
    except Exception as e:
        print(f"呼号: {call_sign:<6} 类型: {test_type:<10} 发生错误: {str(e)} 状态: 失败")
        fail_count += 1

print("=" * 70)
print(f"测试摘要: 通过 {pass_count}/{len(test_cases)}, 失败 {fail_count}/{len(test_cases)}")
if fail_count == 0:
    print("所有测试通过！")
else:
    print("注意：有测试用例未通过，请检查代码！")