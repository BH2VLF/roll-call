import json
from datetime import datetime

def load_table(file_path):
    """加载JSON格式的表数据"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def compare_tables(local, server):
    """比较本地表和服务端表的差异"""
    changes = {
        'added': [],
        'modified': [],
        'deleted': []
    }
    
    # 创建ID映射
    local_map = {item['id']: item for item in local['users']}
    server_map = {item['id']: item for item in server['users']}
    
    # 检查新增和修改的记录
    for id, server_item in server_map.items():
        if id not in local_map:
            changes['added'].append(server_item)
        elif server_item != local_map[id]:
            changes['modified'].append(server_item)
    
    # 检查删除的记录
    for id, local_item in local_map.items():
        if id not in server_map:
            changes['deleted'].append(local_item)
    
    return changes

def update_local_table(local_path, changes):
    """更新本地表数据"""
    with open(local_path, 'r+', encoding='utf-8') as f:
        data = json.load(f)
        
        # 更新修改的记录
        for modified in changes['modified']:
            for i, item in enumerate(data['users']):
                if item['id'] == modified['id']:
                    data['users'][i] = modified
                    break
        
        # 添加新记录
        data['users'].extend(changes['added'])
        
        # 删除记录
        data['users'] = [item for item in data['users'] 
                        if item['id'] not in [d['id'] for d in changes['deleted']]]
        
        # 更新最后修改时间
        data['last_updated'] = datetime.now().isoformat()
        
        # 写回文件
        f.seek(0)
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.truncate()

if __name__ == "__main__":
    print("=== 表更新检查测试 ===")
    try:
        local = load_table('local_table.json')
        server = load_table('server_table.json')
        
        print("本地表最后更新:", local['last_updated'])
        print("服务端表最后更新:", server['last_updated'])
        
        if local['last_updated'] == server['last_updated']:
            print("表数据相同，无需更新")
        else:
            changes = compare_tables(local, server)
            print("\n检测到变化:")
            print(f"新增记录: {len(changes['added'])}条")
            print(f"修改记录: {len(changes['modified'])}条")
            print(f"删除记录: {len(changes['deleted'])}条")
            
            if input("\n确认更新本地表? (y/n): ").lower() == 'y':
                update_local_table('local_table.json', changes)
                print("本地表已更新")
    except Exception as e:
        print(f"发生错误: {str(e)}")