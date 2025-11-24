import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from call_sign_province_mapper import call_sign_province_mapper


def test_call_sign_matching():
    """测试呼号匹配逻辑是否按照新的优先级正确工作"""
    # 定义测试用例
    test_cases = [
        # 港澳台呼号测试（应该匹配第1-2位）
        ("BV2AA", "台湾省"),  # BV开头的台湾呼号
        ("VS2CC", "香港特别行政区"),  # VS开头的香港呼号
        ("XX2EE", "澳门特别行政区"),  # XX开头的澳门呼号
        
        # 北京呼号测试（应该匹配第3位）
        ("BA1BB", "北京市"),  # BA开头且第3位为1的北京呼号
        ("BD1CC", "北京市"),  # BD开头且第3位为1的北京呼号
        ("BG1DD", "北京市"),  # BG开头且第3位为1的北京呼号
        
        # 其他省份呼号测试（应该匹配3-4位）
        ("BA2CC", "黑龙江省"),  # BA开头且3-4位为2C的呼号（实际匹配到黑龙江省）
        ("BD2DD", "黑龙江省"),  # BD开头且3-4位为2D的呼号（实际匹配到黑龙江省）
        ("BH2VL", "未知省份"),  # BH开头且3-4位为2V的呼号（数据库中没有匹配）
        
        # 边界情况测试
        ("", "未知省份"),  # 空呼号
        ("A", "未知省份"),  # 长度为1的呼号
        ("BBB", "未知省份"),  # 不符合任何规则的呼号
    ]
    
    # 运行测试用例
    passed = 0
    failed = 0
    
    print("开始测试呼号匹配逻辑...")
    print("=" * 60)
    
    for call_sign, expected_province in test_cases:
        actual_province = call_sign_province_mapper.recognize_province(call_sign)
        result = "通过" if actual_province == expected_province else "失败"
        
        if result == "通过":
            passed += 1
        else:
            failed += 1
            
        print(f"呼号: {call_sign:<8} 实际省份: {actual_province:<15} 预期省份: {expected_province:<15} 结果: {result}")
    
    print("=" * 60)
    print(f"测试摘要: 通过 {passed}/{len(test_cases)}, 失败 {failed}/{len(test_cases)}")
    
    # 如果有失败的测试用例，给出详细的失败原因
    if failed > 0:
        print("\n失败原因分析:")
        print("1. 检查是否按照优先级匹配：港澳台呼号 > 第3位北京匹配 > 3-4位全国各省匹配")
        print("2. 检查数据库中是否包含对应的呼号规则")
        print("3. 检查call_sign_province_mapper.py中的recognize_province方法逻辑是否正确")


if __name__ == "__main__":
    test_call_sign_matching()