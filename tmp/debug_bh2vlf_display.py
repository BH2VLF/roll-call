import sqlite3
from call_sign_province_mapper import call_sign_province_mapper

# 连接到数据库
def debug_bh2vlf_display():
    print("=== BH2VLF呼号显示问题调试 ===")
    
    # 1. 测试呼号识别
    recognition_result = call_sign_province_mapper.recognize_province_with_details('BH2VLF')
    print(f"呼号识别结果: {recognition_result}")
    
    # 2. 检查数据库中的呼号库信息
    try:
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        
        # 检查call_sign_library表
        print("\n查询call_sign_library表:")
        cursor.execute("SELECT qth, equipment, power, province FROM call_sign_library WHERE call_sign = ?", ('BH2VLF',))
        result = cursor.fetchone()
        if result:
            qth, equipment, power, saved_province = result
            print(f"找到记录: qth={qth}, equipment={equipment}, power={power}, province={saved_province}")
        else:
            print("在call_sign_library表中未找到记录")
        
        # 检查call_signs表
        print("\n查询call_signs表:")
        cursor.execute("SELECT qth, equipment, power, access_method, last_updated FROM call_signs WHERE call_sign = ?", ('BH2VLF',))
        result = cursor.fetchone()
        if result:
            qth, equipment, power, access_method, last_updated = result
            print(f"找到记录: qth={qth}, equipment={equipment}, power={power}, access_method={access_method}, last_updated={last_updated}")
        else:
            print("在call_signs表中未找到记录")
        
        # 检查2V代码对应的省份
        print("\n查询2V代码对应的省份:")
        cursor.execute("SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix = ?", ('2V',))
        result = cursor.fetchone()
        if result:
            prefix, district = result
            print(f"代码2V对应的省份: {district}")
        else:
            print("未找到2V代码对应的省份")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"数据库查询错误: {str(e)}")
    
    # 3. 模拟on_call_sign_change的处理逻辑
    print("\n模拟on_call_sign_change处理逻辑:")
    recognized_province = recognition_result['province']
    
    # 模拟省份设置
    print(f"设置省份信息: {recognized_province}")
    
    # 模拟城市设置
    # 假设QTH为'辽宁省-辽阳市'
    simulated_qth = '辽宁省-辽阳市'
    print(f"模拟QTH: {simulated_qth}")
    
    # 模拟分割QTH
    if recognized_province and simulated_qth.startswith(recognized_province):
        city_part = simulated_qth[len(recognized_province):].strip().lstrip('省市区县-')
        print(f"提取的城市部分: {city_part}")
    else:
        city_part = simulated_qth
        print(f"整个QTH作为城市部分: {city_part}")
    
    print("\n=== 调试完成 ===")

if __name__ == '__main__':
    debug_bh2vlf_display()