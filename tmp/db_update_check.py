import sqlite3
import os
from datetime import datetime

def init_test_db(db_path):
    """初始化测试数据库"""
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE users(
            id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER
        )
    """)
    conn.executemany(
        "INSERT INTO users VALUES(?,?,?)",
        [(1,'张三',25), (2,'李四',30), (3,'王五',28)]
    )
    conn.commit()
    return conn

def get_db_connection(db_path):
    """获取数据库连接"""
    return sqlite3.connect(db_path)

def compare_tables(master_conn, replica_conn):
    """比较主从数据库差异"""
    changes = {
        'added': [],
        'modified': [],
        'deleted': []
    }
    
    # 获取主库数据
    master_cur = master_conn.cursor()
    master_cur.execute("SELECT id, name, age FROM users")
    master_data = {row[0]: row for row in master_cur.fetchall()}
    
    # 获取从库数据
    replica_cur = replica_conn.cursor()
    replica_cur.execute("SELECT id, name, age FROM users")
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

def update_replica(replica_conn, changes):
    """更新从数据库"""
    try:
        cur = replica_conn.cursor()
        
        # 更新修改的记录
        for row in changes['modified']:
            cur.execute("UPDATE users SET name=?, age=? WHERE id=?", 
                       (row[1], row[2], row[0]))
        
        # 添加新记录
        for row in changes['added']:
            cur.execute("INSERT INTO users VALUES(?,?,?)", row)
        
        # 删除记录
        for row in changes['deleted']:
            cur.execute("DELETE FROM users WHERE id=?", (row[0],))
        
        replica_conn.commit()
        return True
    except Exception as e:
        replica_conn.rollback()
        print(f"更新失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("=== 数据库更新检查测试 ===")
    
    # 初始化测试数据库
    print("初始化测试数据库...")
    master_conn = init_test_db('master.db')
    replica_conn = init_test_db('replica.db')
    
    # 修改主库模拟服务端更新
    print("模拟服务端数据更新...")
    master_conn.execute("UPDATE users SET age=32 WHERE id=2")  # 修改李四年龄
    master_conn.execute("DELETE FROM users WHERE id=3")        # 删除王五
    master_conn.execute("INSERT INTO users VALUES(4,'赵六',35)") # 新增赵六
    master_conn.commit()
    
    replica_conn = get_db_connection('replica.db')
    
    changes = compare_tables(master_conn, replica_conn)
    print("\n检测到变化:")
    print(f"新增记录: {len(changes['added'])}条")
    print(f"修改记录: {len(changes['modified'])}条")
    print(f"删除记录: {len(changes['deleted'])}条")
    
    if input("\n确认更新从数据库? (y/n): ").lower() == 'y':
        if update_replica(replica_conn, changes):
            print("从数据库已更新")
        else:
            print("更新失败")
    
    master_conn.close()
    replica_conn.close()