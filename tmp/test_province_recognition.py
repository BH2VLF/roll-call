import call_sign_province_mapper

# 测试各种呼号格式
test_calls = [
    "BH2VLF",  # 应该识别为河北省
    "BA1AA",   # 应该识别为北京市
    "BD2AA",   # 应该识别为河北省
    "BG3AA",   # 应该识别为内蒙古自治区
    "BI4AA",   # 应该识别为山西省
    "BD5AA",   # 应该识别为山东省
    "BH6AA",   # 应该识别为河南省
    "BA7AA",   # 应该识别为辽宁省
    "BH8AA",   # 应该识别为吉林省
    "BI9AA",   # 应该识别为黑龙江省
    "BD0AA"    # 应该识别为澳门特别行政区
]

print("呼号识别省份测试结果：")
print("=" * 40)

for call in test_calls:
    province = call_sign_province_mapper.call_sign_province_mapper.recognize_province(call)
    print(f"呼号: {call} -> 省份: {province}")

# 特别测试用户提到的BH2
print("\n特别测试:")
print(f"呼号: BH2 -> 省份: {call_sign_province_mapper.call_sign_province_mapper.recognize_province('BH2')}")