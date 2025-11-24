import requests

# 测试设备API
r = requests.get('http://127.0.0.1:4567/api/equipment?password=admin123')
data = r.json()
print(f'返回设备数量: {len(data)}')
print('最后5条设备记录:')
for item in data[-5:]:
    print(f'ID: {item["id"]}, 品牌: {item["brand"]}, 型号: {item["model"]}')