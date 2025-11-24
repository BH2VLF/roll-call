import requests
import json
import time

def test_edit_function():
    """测试设备修改功能"""
    base_url = "http://127.0.0.1:4567"
    password = "admin123"
    
    print("=== 测试设备修改功能 ===")
    
    # 1. 先获取设备列表
    print("\n1. 获取设备列表")
    try:
        response = requests.get(f"{base_url}/api/equipment?password={password}")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 0:
                print(f"成功获取设备列表，共 {len(data)} 个设备")
                test_device = data[0]  # 使用第一个设备进行测试
                print(f"测试设备: ID={test_device['id']}, 品牌={test_device['brand']}, 型号={test_device['model']}")
                
                # 2. 测试修改设备
                print("\n2. 测试修改设备")
                # 使用时间戳确保品牌和型号唯一
                timestamp = str(int(time.time()))
                form_data = {
                    'id': test_device['id'],
                    'brand': f'测试修改品牌_{timestamp}',
                    'model': f'测试修改型号_{timestamp}',
                    'password': password
                }
                
                response = requests.put(f"{base_url}/api/equipment", data=form_data)
                print(f"修改状态码: {response.status_code}")
                print(f"修改响应: {response.text}")
                
                if response.status_code == 200:
                    data = response.json()
                    print("设备修改成功")
                    
                    # 3. 验证修改结果
                    print("\n3. 验证修改结果")
                    response = requests.get(f"{base_url}/api/equipment?password={password}")
                    if response.status_code == 200:
                        data = response.json()
                        modified_device = next((item for item in data if item['id'] == test_device['id']), None)
                        if modified_device:
                            print(f"修改后设备: ID={modified_device['id']}, 品牌={modified_device['brand']}, 型号={modified_device['model']}")
                            if modified_device['brand'] == f'测试修改品牌_{timestamp}' and modified_device['model'] == f'测试修改型号_{timestamp}':
                                print("✓ 修改功能验证成功")
                            else:
                                print("✗ 修改功能验证失败")
                        else:
                            print("✗ 未找到修改后的设备")
                    else:
                        print("✗ 获取修改后设备列表失败")
                        
                else:
                    print("✗ 设备修改失败")
                    
            else:
                print("没有设备可用于测试")
        else:
            print("获取设备列表失败")
            
    except Exception as e:
        print(f"测试过程中出错: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_edit_function()