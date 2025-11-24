import os
import sys

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from call_sign_province_mapper import call_sign_province_mapper
from chinese_call_sign_database import ChineseCallSignDatabase


def debug_call_sign_matching(call_sign):
    """详细调试特定呼号的匹配过程"""
    print(f"\n详细调试呼号: {call_sign}")
    print("=" * 60)
    
    # 1. 检查原始呼号
    print(f"原始呼号: '{call_sign}'")
    call_sign_upper = call_sign.strip().upper()
    print(f"标准化后: '{call_sign_upper}'")
    print(f"长度: {len(call_sign_upper)}")
    print(f"是否以B开头: {call_sign_upper.startswith('B')}")
    
    # 2. 获取数据库实例
    db = ChineseCallSignDatabase('call_sign_history.db')
    print("数据库实例已创建")
    
    # 3. 测试第1-2位匹配
    if len(call_sign_upper) >= 2:
        first_two = call_sign_upper[:2]
        result = db.query_province_by_code(first_two)
        print(f"第1-2位字符: '{first_two}', 匹配结果: {result}")
    
    # 4. 测试第3位匹配（北京）
    if len(call_sign_upper) >= 3:
        third_char = call_sign_upper[2]
        print(f"第3位字符: '{third_char}', 是否为北京代码('1'): {third_char == '1'}")
    
    # 5. 测试第3-4位匹配
    if len(call_sign_upper) >= 4:
        region_code = call_sign_upper[2:4]
        result = db.query_province_by_code(region_code)
        print(f"第3-4位字符: '{region_code}', 匹配结果: {result}")
    
    # 6. 测试完整的识别结果
    final_result = call_sign_province_mapper.recognize_province(call_sign)
    print(f"\n最终识别结果: {final_result}")
    print("=" * 60)


def main():
    """测试多个呼号的匹配过程"""
    # 测试失败的呼号
    call_signs_to_test = ["BH2VL", "BA2CC", "BD2DD"]
    
    for call_sign in call_signs_to_test:
        debug_call_sign_matching(call_sign)
    
    # 测试成功的呼号作为参考
    reference_call_signs = ["BV2AA", "VS2CC", "BA1BB"]
    print("\n\n参考成功匹配的呼号:")
    for call_sign in reference_call_signs:
        debug_call_sign_matching(call_sign)


if __name__ == "__main__":
    main()