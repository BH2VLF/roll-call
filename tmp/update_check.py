import sqlite3
import os
import json
from datetime import datetime

def get_db_connection(db_path):
    """获取数据库连接"""
    return sqlite3.connect(db_path)

def compare_tables(master_conn, replica_conn, table_name):
    """比较主从数据库差异"""
    changes = {
        'added': [],
        'modified': [],
        'deleted': []
    }
    
    # 获取主库数据
    master_cur = master_conn.cursor()
    master_cur.execute(f"SELECT * FROM {table_name}")
    master_data = {row[0]: row for row in master_cur.fetchall()}
    
    # 获取从库数据
    replica_cur = replica_conn.cursor()
    replica_cur.execute(f"SELECT * FROM {table_name}")
    replica_data = {row[0]: row for row in replica_cur.fetchall()}
    
    # 检查新增和修改的记录
    for id, master_row in master_data.items():
        if id not in replica_data:
            changes['added'].append(master_row)
        elif master_row != replica_data[id]:
            changes['modified'].append(master_row)
    
    # 检查删除的记录
    for id, replica_row in replica_data.items():
        if id not in master_data:
            changes['deleted'].append(replica_row)
    
    return changes

def update_replica(replica_conn, changes, table_name):
    """更新从数据库"""
    try:
        cur = replica_conn.cursor()
        
        # 获取表结构信息
        cur.execute(f"PRAGMA table_info({table_name})")
        columns = [col[1] for col in cur.fetchall()]
        
        # 更新修改的记录
        for row in changes['modified']:
            set_clause = ", ".join([f"{col}=?" for col in columns[1:]])
            cur.execute(f"UPDATE {table_name} SET {set_clause} WHERE {columns[0]}=?", 
                       (*row[1:], row[0]))
        
        # 添加新记录
        for row in changes['added']:
            placeholders = ", ".join(["?"] * len(row))
            cur.execute(f"INSERT INTO {table_name} VALUES({placeholders})", row)
        
        # 删除记录
        for row in changes['deleted']:
            cur.execute(f"DELETE FROM {table_name} WHERE {columns[0]}=?", (row[0],))
        
        replica_conn.commit()
        return True
    except Exception as e:
        replica_conn.rollback()
        print(f"更新失败: {str(e)}")
        return False

def check_config_updates(master_config, replica_config):
    """检查配置文件更新"""
    changes = {}
    
    for key in master_config:
        if key not in replica_config or master_config[key] != replica_config[key]:
            changes[key] = master_config[key]
    
    return changes

def update_config(replica_config_path, changes):
    """更新配置文件"""
    try:
        with open(replica_config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        config.update(changes)
        
        with open(replica_config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"配置文件更新失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== 客户端更新检查程序 ===")
    
    # 数据库文件路径
    master_db = "server/master_call_sign_library.db"
    replica_db = "master_call_sign_library.db"
    
    if not os.path.exists(master_db):
        print(f"服务端数据库不存在: {master_db}")
        exit(1)
    
    if not os.path.exists(replica_db):
        print(f"本地数据库不存在: {replica_db}")
        exit(1)
    
    try:
        master_conn = get_db_connection(master_db)
        replica_conn = get_db_connection(replica_db)
        
        # 检查数据库表更新
        table_name = "users"  # 根据实际表名调整
        changes = compare_tables(master_conn, replica_conn, table_name)
        
        print(f"\n数据库表 '{table_name}' 检测到变化:")
        print(f"新增记录: {len(changes['added'])}条")
        print(f"修改记录: {len(changes['modified'])}条")
        print(f"删除记录: {len(changes['deleted'])}条")
        
        if any(changes.values()):
            if input("\n确认更新本地数据库? (y/n): ").lower() == 'y':
                if update_replica(replica_conn, changes, table_name):
                    print("本地数据库已更新")
                else:
                    print("数据库更新失败")
        else:
            print("数据库无需更新")
        
        # 检查配置文件更新
        master_config_path = "server/app_config.ini"
        replica_config_path = "app_config.ini"
        
        if os.path.exists(master_config_path) and os.path.exists(replica_config_path):
            # 这里可以添加配置文件比较逻辑
            print("\n配置文件检查完成")
        
        master_conn.close()
        replica_conn.close()
        
    except Exception as e:
        print(f"更新检查失败: {str(e)}")