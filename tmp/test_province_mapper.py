try:
    from call_sign_province_mapper import CallSignProvinceMapper
    print("=== 测试CallSignProvinceMapper类 ===\n=== 测试呼号省份识别功能 ===")
    
    # 测试用例：各种格式的呼号
    test_cases = [
        ('BH2VLF', '辽宁省'),     # 标准格式呼号，第3-4位是2V
        ('BA1AA', '北京市'),      # 标准格式呼号，第3位是1
        ('BD2AA', '黑龙江省'),    # 标准格式呼号，第3-4位是2A
        ('BG3AA', '天津市'),      # 标准格式呼号，第3-4位是3A
        ('BI4AA', '上海市'),      # 标准格式呼号，第3-4位是4A
        ('BD5AA', '浙江省'),      # 标准格式呼号，第3-4位是5A
        ('BA1', '北京市'),        # 短呼号，第3位是1
        ('BH2VLF123', '辽宁省'), # 长呼号，第3-4位是2V
        ('K1ABC', ''),           # 非中国呼号（不以B开头）
        ('ABC', ''),             # 短呼号（长度不足3位）
        ('', ''),                # 空呼号
        ('BN2AA', '黑龙江省'),   # 测试新添加的两位代码映射
        ('BA3A', '天津市'),      # 测试华北地区代码
        ('BA4A', '上海市'),      # 测试华东地区代码
        ('BA5A', '浙江省'),      # 测试华东地区代码
        ('BH1ABC', '北京市'),     # 原始测试用例
        ('BG2XYZ', '河北省'),     # 原始测试用例
        ('BD3TEST', '内蒙古自治区'), # 原始测试用例
        ('BA7DEMO', '辽宁省'),   # 原始测试用例
    ]
    
    # 运行测试用例
    pass_count = 0
    fail_count = 0
    
    for call_sign, expected_province in test_cases:
        try:
            # 使用映射器识别省份
            recognized_province = CallSignProvinceMapper.recognize_province(call_sign)
            
            # 检查结果是否符合预期
            if recognized_province == expected_province:
                result = "通过"
                pass_count += 1
            else:
                result = "失败"
                fail_count += 1
            
            print(f"呼号: '{call_sign}'\n  识别结果: '{recognized_province}'\n  预期结果: '{expected_province}'\n  测试结果: {result}")
        except Exception as e:
            fail_count += 1
            print(f"呼号: '{call_sign}'\n  测试失败: 发生异常 - {str(e)}")
        
    # 输出测试统计信息
    print(f"\n=== 测试统计 ===\n通过测试: {pass_count}\n失败测试: {fail_count}\n总测试数: {pass_count + fail_count}")
    
    if fail_count == 0:
        print("\n所有测试通过！")
    else:
        print(f"\n测试失败，请检查问题。")
except Exception as e:
    print(f'导入失败: {e}')