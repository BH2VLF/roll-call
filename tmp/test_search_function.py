import sys
import os

# 添加服务器目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'server'))

# 导入upload_server模块
from upload_server import search_call_sign

# 测试搜索函数
call_sign_to_search = 'BH2'
print(f'搜索呼号: {call_sign_to_search}')

results = search_call_sign(call_sign_to_search)

print(f'搜索结果数量: {len(results)}')
for i, result in enumerate(results):
    print(f'结果 {i+1}: {result}')