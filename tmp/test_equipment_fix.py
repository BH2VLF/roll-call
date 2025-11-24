import requests
import json

def test_equipment_api():
    """测试设备管理API"""
    base_url = "http://127.0.0.1:4567"
    password = "admin123"
    
    print("=== 测试设备管理API ===")
    
    # 测试获取设备列表
    print("\n1. 测试获取设备列表")
    try:
        response = requests.get(f"{base_url}/api/equipment?password={password}")
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text[:500]}...")  # 只显示前500个字符
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"成功获取设备列表，共 {len(data)} 个设备")
                if len(data) > 0:
                    print(f"第一个设备: {data[0]}")
            else:
                print("响应格式不是列表")
        else:
            print("获取设备列表失败")
            
    except Exception as e:
        print(f"获取设备列表时出错: {e}")
    
    # 测试添加设备
    print("\n2. 测试添加设备")
    try:
        form_data = {
            'brand': '测试品牌',
            'model': '测试型号',
            'password': password
        }
        response = requests.post(f"{base_url}/api/equipment", data=form_data)
        print(f"状态码: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            print("添加设备成功")
        else:
            print("添加设备失败")
            
    except Exception as e:
        print(f"添加设备时出错: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_equipment_api()