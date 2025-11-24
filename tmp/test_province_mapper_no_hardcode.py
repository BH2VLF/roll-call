import os
from call_sign_province_mapper import CallSignProvinceMapper
from chinese_call_sign_database import ChineseCallSignDatabase

class ProvinceMapperTester:
    def __init__(self):
        # 初始化数据库并添加一些测试数据
        self.init_test_data()
        
    def init_test_data(self):
        """初始化测试数据"""
        db = ChineseCallSignDatabase('call_sign_history.db')
        
        # 添加一些测试规则，确保我们可以正确测试
        test_rules = [
            ('2A', '黑龙江省', '东北地区', '呼号代码', '呼号第3-4位代码'),
            ('2V', '辽宁省', '东北地区', '呼号代码', '呼号第3-4位代码'),
            ('7D', '福建省', '华东地区', '呼号代码', '呼号第3-4位代码'),
            ('2X', '河北省', '华北地区', '呼号代码', '呼号第3-4位代码'),
            ('3T', '内蒙古自治区', '华北地区', '呼号代码', '呼号第3-4位代码'),
            ('1A', '北京市', '华北地区', '呼号代码', '呼号第3-4位代码')
        ]
        
        for prefix, district, region, call_sign_type, description in test_rules:
            db.add_call_sign_rule(prefix, district, region, call_sign_type, description)
        
        print("已初始化测试数据到数据库")
    
    def run_tests(self):
        """运行测试用例"""
        test_cases = [
            ('BN2AA', '黑龙江省'),  # 测试2A代码
            ('BA7DEMO', '福建省'),  # 测试7D代码
            ('BG2XYZ', '河北省'),   # 测试2X代码
            ('BD3TEST', '内蒙古自治区'), # 测试3T代码
            ('BH2VLF', '辽宁省'),   # 测试2V代码
            ('BA1AA', '北京市'),     # 测试1A代码，第3-4位是"1A"
            ('Invalid', '未知省份'),  # 无效呼号
            ('B123', '未知省份'),    # 长度不足
            ('AB123', '未知省份')    # 不以B开头
        ]
        
        passed = 0
        failed = 0
        
        print("\n===== 呼号省份识别测试 =====")
        for call_sign, expected in test_cases:
            result = CallSignProvinceMapper.recognize_province(call_sign)
            status = "通过 ✓" if result == expected else "失败 ✗"
            print(f"呼号: {call_sign}, 预期: {expected}, 实际: {result}, 状态: {status}")
            
            if result == expected:
                passed += 1
            else:
                failed += 1
        
        print("\n===== 测试摘要 =====")
        print(f"通过: {passed}/{len(test_cases)}")
        print(f"失败: {failed}/{len(test_cases)}")
        
        return passed == len(test_cases)

if __name__ == "__main__":
    tester = ProvinceMapperTester()
    all_passed = tester.run_tests()
    
    if all_passed:
        print("\n所有测试通过！")
    else:
        print("\n有测试失败，请检查代码和数据库配置。")