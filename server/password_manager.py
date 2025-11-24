#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务器端密码管理工具
用于在服务器端直接修改API密码
"""

import sqlite3
import hashlib
import sys
import os
import argparse

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def connect_database():
    """连接数据库"""
    # 尝试多个可能的数据库路径
    possible_paths = [
        'call_sign_history.db',
        'server/call_sign_history.db',
        '../call_sign_history.db'
    ]
    
    for db_path in possible_paths:
        if os.path.exists(db_path):
            try:
                conn = sqlite3.connect(db_path)
                return conn, db_path
            except Exception as e:
                print(f"连接数据库 {db_path} 失败: {str(e)}")
                continue
    
    print("错误：找不到 call_sign_history.db 数据库文件")
    return None, None

def hash_password(password):
    """对密码进行SHA256加密"""
    return hashlib.sha256(password.encode()).hexdigest()

def list_passwords(conn):
    """列出当前所有密码类型"""
    cursor = conn.cursor()
    cursor.execute("SELECT password_type, created_at, updated_at FROM api_passwords")
    results = cursor.fetchall()
    
    print("\n当前数据库中的密码类型：")
    print("-" * 60)
    for row in results:
        print(f"类型: {row[0]}")
        print(f"创建时间: {row[1]}")
        print(f"更新时间: {row[2]}")
        print("-" * 60)

def update_password(conn, password_type, new_password):
    """更新指定类型的密码"""
    cursor = conn.cursor()
    
    # 检查密码类型是否存在
    cursor.execute("SELECT id FROM api_passwords WHERE password_type = ?", (password_type,))
    if not cursor.fetchone():
        print(f"错误：密码类型 '{password_type}' 不存在")
        return False
    
    # 更新密码
    password_hash = hash_password(new_password)
    cursor.execute("""
        UPDATE api_passwords 
        SET password_hash = ?, updated_at = CURRENT_TIMESTAMP 
        WHERE password_type = ?
    """, (password_hash, password_type))
    
    conn.commit()
    print(f"✅ 成功更新 {password_type} 密码")
    return True

def verify_password(conn, password_type, input_password):
    """验证密码"""
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM api_passwords WHERE password_type = ?", (password_type,))
    result = cursor.fetchone()
    
    if not result:
        print(f"错误：密码类型 '{password_type}' 不存在")
        return False
    
    stored_hash = result[0]
    input_hash = hash_password(input_password)
    
    if stored_hash == input_hash:
        print(f"✅ 密码验证成功：{password_type}")
        return True
    else:
        print(f"❌ 密码验证失败：{password_type}")
        return False

def init_passwords(conn):
    """初始化密码表（如果不存在）"""
    cursor = conn.cursor()
    
    # 创建密码表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_passwords (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            password_type TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 检查是否已有密码记录
    cursor.execute("SELECT COUNT(*) FROM api_passwords")
    count = cursor.fetchone()[0]
    
    if count == 0:
        # 初始化默认密码
        admin_password_hash = hash_password('admin123')
        upload_password_hash = hash_password('upload123')
        
        cursor.execute("INSERT INTO api_passwords (password_type, password_hash) VALUES (?, ?)", 
                      ('admin', admin_password_hash))
        cursor.execute("INSERT INTO api_passwords (password_type, password_hash) VALUES (?, ?)", 
                      ('upload', upload_password_hash))
        
        conn.commit()
        print("✅ 初始化默认密码完成")
    else:
        print("✅ 密码表已存在")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='服务器端API密码管理工具')
    parser.add_argument('--list', action='store_true', help='列出所有密码类型')
    parser.add_argument('--update', nargs=2, metavar=('TYPE', 'PASSWORD'), 
                       help='更新密码 (TYPE: admin/upload, PASSWORD: 新密码)')
    parser.add_argument('--verify', nargs=2, metavar=('TYPE', 'PASSWORD'),
                       help='验证密码 (TYPE: admin/upload, PASSWORD: 要验证的密码)')
    parser.add_argument('--init', action='store_true', help='初始化密码表')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("服务器端API密码管理工具")
    print("=" * 60)
    
    # 连接数据库
    conn, db_path = connect_database()
    if not conn:
        return 1
    
    try:
        if args.init:
            init_passwords(conn)
        
        elif args.list:
            list_passwords(conn)
        
        elif args.update:
            password_type, new_password = args.update
            if password_type not in ['admin', 'upload']:
                print("错误：密码类型必须是 'admin' 或 'upload'")
                return 1
            
            if update_password(conn, password_type, new_password):
                print(f"密码更新成功！请重启服务器以使更改生效。")
            else:
                return 1
        
        elif args.verify:
            password_type, password = args.verify
            if password_type not in ['admin', 'upload']:
                print("错误：密码类型必须是 'admin' 或 'upload'")
                return 1
            
            verify_password(conn, password_type, password)
        
        else:
            # 交互模式
            print(f"数据库路径: {db_path}")
            
            while True:
                print("\n请选择操作：")
                print("1. 列出所有密码类型")
                print("2. 更新密码")
                print("3. 验证密码")
                print("4. 初始化密码表")
                print("5. 退出")
                
                choice = input("\n请输入选择 (1-5): ").strip()
                
                if choice == '1':
                    list_passwords(conn)
                
                elif choice == '2':
                    print("\n可用的密码类型：")
                    print("- admin: 管理员密码")
                    print("- upload: 上传密码")
                    
                    password_type = input("请输入密码类型: ").strip()
                    new_password = input("请输入新密码: ").strip()
                    
                    if password_type and new_password:
                        if password_type in ['admin', 'upload']:
                            if update_password(conn, password_type, new_password):
                                print("密码更新成功！请重启服务器以使更改生效。")
                        else:
                            print("错误：密码类型必须是 'admin' 或 'upload'")
                    else:
                        print("密码类型和新密码不能为空")
                
                elif choice == '3':
                    password_type = input("请输入密码类型: ").strip()
                    password = input("请输入要验证的密码: ").strip()
                    
                    if password_type and password:
                        if password_type in ['admin', 'upload']:
                            verify_password(conn, password_type, password)
                        else:
                            print("错误：密码类型必须是 'admin' 或 'upload'")
                    else:
                        print("密码类型和密码不能为空")
                
                elif choice == '4':
                    init_passwords(conn)
                
                elif choice == '5':
                    print("退出程序")
                    break
                
                else:
                    print("无效选择，请重新输入")
    
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
        return 1
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return 1
    finally:
        conn.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
