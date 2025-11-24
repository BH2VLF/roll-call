import sqlite3
import os
import sys

def migrate_tables():
    """将api_passwords和mobile_roll_call_records表从call_sign_history.db移动到master_call_sign_library.db"""
    
    # 检查源数据库是否存在
    if not os.path.exists('call_sign_history.db'):
        print("错误: call_sign_history.db 不存在")
        return False
    
    if not os.path.exists('master_call_sign_library.db'):
        print("错误: master_call_sign_library.db 不存在")
        return False
    
    try:
        # 连接源数据库
        src_conn = sqlite3.connect('call_sign_history.db')
        src_cursor = src_conn.cursor()
        
        # 连接目标数据库
        dst_conn = sqlite3.connect('master_call_sign_library.db')
        dst_cursor = dst_conn.cursor()
        
        # 检查源数据库中是否存在目标表
        src_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('api_passwords', 'mobile_roll_call_records')")
        tables_to_migrate = src_cursor.fetchall()
        
        if not tables_to_migrate:
            print("源数据库中未找到需要迁移的表")
            return False
        
        print(f"找到需要迁移的表: {[table[0] for table in tables_to_migrate]}")
        
        # 迁移每个表
        for table_name, in tables_to_migrate:
            print(f"\n正在迁移表: {table_name}")
            
            # 获取表结构
            src_cursor.execute(f"PRAGMA table_info({table_name})")
            columns = src_cursor.fetchall()
            print(f"表结构: {[col[1] for col in columns]}")
            
            # 在目标数据库中创建表
            create_table_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ("
            column_defs = []
            for col in columns:
                col_def = f"{col[1]} {col[2]}"
                if col[3]:  # 如果NOT NULL
                    col_def += " NOT NULL"
                if col[5]:  # 如果PRIMARY KEY
                    col_def += " PRIMARY KEY"
                column_defs.append(col_def)
            create_table_sql += ", ".join(column_defs) + ")"
            
            dst_cursor.execute(create_table_sql)
            print(f"在目标数据库中创建表 {table_name}")
            
            # 复制数据
            src_cursor.execute(f"SELECT * FROM {table_name}")
            rows = src_cursor.fetchall()
            
            if rows:
                # 构建INSERT语句
                placeholders = ", ".join(["?"] * len(columns))
                insert_sql = f"INSERT INTO {table_name} VALUES ({placeholders})"
                
                # 插入数据
                dst_cursor.executemany(insert_sql, rows)
                print(f"复制了 {len(rows)} 条记录到目标数据库")
            else:
                print("源表中没有数据")
        
        # 提交更改
        dst_conn.commit()
        
        # 验证迁移结果
        for table_name, in tables_to_migrate:
            dst_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            dst_count = dst_cursor.fetchone()[0]
            src_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            src_count = src_cursor.fetchone()[0]
            
            print(f"\n验证表 {table_name}:")
            print(f"  源数据库记录数: {src_count}")
            print(f"  目标数据库记录数: {dst_count}")
            
            if dst_count == src_count:
                print(f"  ✓ 表 {table_name} 迁移成功")
            else:
                print(f"  ✗ 表 {table_name} 迁移失败，记录数不匹配")
                return False
        
        # 关闭连接
        src_conn.close()
        dst_conn.close()
        
        print("\n✓ 所有表迁移完成！")
        return True
        
    except Exception as e:
        print(f"迁移过程中出错: {str(e)}")
        return False

def update_server_config():
    """更新服务器配置，使用单一数据库"""
    try:
        # 读取upload_server.py文件
        with open('upload_server.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 替换数据库路径配置
        old_config = "HISTORY_DB_PATH = config.get('Database', 'HistoryDBPath', fallback=os.path.abspath(os.path.join(os.path.dirname(__file__), 'call_sign_history.db'))"
        new_config = "HISTORY_DB_PATH = MASTER_DB_PATH  # 使用主数据库"
        
        content = content.replace(old_config, new_config)
        
        # 写入更新后的内容
        with open('upload_server.py', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✓ 服务器配置已更新")
        return True
        
    except Exception as e:
        print(f"更新服务器配置时出错: {str(e)}")
        return False

if __name__ == "__main__":
    print("开始迁移数据库表...")
    
    # 备份原始数据库
    if os.path.exists('master_call_sign_library.db'):
        import shutil
        backup_file = 'master_call_sign_library.db.backup'
        shutil.copy2('master_call_sign_library.db', backup_file)
        print(f"✓ 已备份主数据库到: {backup_file}")
    
    # 迁移表
    if migrate_tables():
        # 更新服务器配置
        if update_server_config():
            print("\n✓ 数据库迁移和配置更新完成！")
            print("✓ 现在所有数据都存储在 master_call_sign_library.db 中")
            print("✓ 可以安全删除 call_sign_history.db 文件")
        else:
            print("\n✗ 配置更新失败，请手动检查")
    else:
        print("\n✗ 数据库迁移失败")