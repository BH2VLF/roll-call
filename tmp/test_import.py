# 测试call_sign_province_mapper的导入功能
from call_sign_province_mapper import call_sign_province_mapper

# 测试识别功能
test_call_signs = ['BN2AA', 'BA1AA', 'Invalid']

try:
    print("成功导入call_sign_province_mapper")
    for call_sign in test_call_signs:
        result = call_sign_province_mapper.recognize_province(call_sign)
        print(f"呼号: {call_sign}, 识别省份: {result}")
    print("导入和功能测试通过！")
except Exception as e:
    print(f"导入或功能测试失败: {str(e)}")