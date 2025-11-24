from call_sign_province_mapper import call_sign_province_mapper, CallSignProvinceMapper

# 测试BH2VLF呼号识别 - 简单版本
province = call_sign_province_mapper.recognize_province('BH2VLF')
print('BH2VLF呼号识别结果(简单版):')
print(f'省份: {province}')

# 测试BH2VLF呼号识别 - 详细版本
result = call_sign_province_mapper.recognize_province_with_details('BH2VLF')
print('\nBH2VLF呼号识别结果(详细版):')
print(f'省份: {result["province"]}')
print(f'匹配类型: {result["match_type"]}')
print(f'匹配字符: {result["matched_chars"]}')
print(f'位置: {result["position"]}')
print(f'是否有效: {result["is_valid"]}')

# 查看数据库中2V规则对应的省份
db = CallSignProvinceMapper.get_db_instance()
if db and db != False:
    two_v_province = db.query_province_by_code('2V')
    print(f"\n数据库中'2V'代码对应的省份: {two_v_province}")

# 检查数据库中BH2VLF的完整信息
if db and db != False:
    try:
        call_sign_info = db.get_call_sign_info('BH2VLF')
        print(f"\nBH2VLF的完整数据库信息:")
        if call_sign_info:
            print(f'前缀: {call_sign_info.get("prefix", "未知")}')
            print(f'地区: {call_sign_info.get("district", "未知")}')
            print(f'区域: {call_sign_info.get("region", "未知")}')
            print(f'呼号类型: {call_sign_info.get("call_sign_type", "未知")}')
            print(f'描述: {call_sign_info.get("description", "未知")}')
        else:
            print('未找到BH2VLF的完整信息')
    except Exception as e:
        print(f"获取BH2VLF信息时出错: {str(e)}")
else:
    print("无法连接到数据库")

print('\n测试总结:')
print(f'BH2VLF呼号识别结果: {province}')
print(f'匹配方式: 通过第3-4位字符"{result["matched_chars"]}"匹配')