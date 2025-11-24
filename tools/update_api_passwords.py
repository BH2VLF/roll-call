#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API密码管理工具
用于直接修改call_sign_history.db中的API密码
"""

import sqlite3
import hashlib
import sys
import os

def connect_database():
    """连接数据库"""
    db_path = 'call_sign_history.db'
    if not os.path.exists(db_path):
        print(f"错误：数据库文件 {db_path} 不存在")
        return None
    
    try:
        conn = sqlite3.connect(db_path)
        return conn
    except Exception as e:
        print(f"连接数据库失败: {str(e)}")
        return None

def hash_password(password):
    """对密码进行SHA256加密"""
    return hashlib.sha256(password.encode()).hexdigest()

def list_passwords(conn):
    """列出当前所有密码类型"""
    cursor = conn.cursor()
    cursor.execute("SELECT password_type, created_at, updated_at FROM api_passwords")
    results = cursor.fetchall()
    
    print("\n当前数据库中的密码类型：")
    print("-" * 50)
    for row in results:
        print(f"类型: {row[0]}")
        print(f"创建时间: {row[1]}")
        print(f"更新时间: {row[2]}")
        print("-" * 50)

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
    print(f"成功更新 {password_type} 密码")
    return True

def add_password(conn, password_type, password):
    """添加新的密码类型"""
    cursor = conn.cursor()
    
    # 检查是否已存在
    cursor.execute("SELECT id FROM api_passwords WHERE password_type = ?", (password_type,))
    if cursor.fetchone():
        print(f"错误：密码类型 '{password_type}' 已存在")
        return False
    
    # 添加新密码
    password_hash = hash_password(password)
    cursor.execute("""
        INSERT INTO api_passwords (password_type, password_hash) 
        VALUES (?, ?)
    """, (password_type, password_hash))
    
    conn.commit()
    print(f"成功添加 {password_type} 密码")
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
        print(f"密码验证成功：{password_type}")
        return True
    else:
        print(f"密码验证失败：{password_type}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("API密码管理工具")
    print("=" * 60)
    
    # 连接数据库
    conn = connect_database()
    if not conn:
        return
    
    try:
        while True:
            print("\n请选择操作：")
            print("1. 列出所有密码类型")
            print("2. 更新密码")
            print("3. 添加新密码类型")
            print("4. 验证密码")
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
                    update_password(conn, password_type, new_password)
                else:
                    print("密码类型和新密码不能为空")
            
            elif choice == '3':
                password_type = input("请输入新密码类型: ").strip()
                password = input("请输入密码: ").strip()
                
                if password_type and password:
                    add_password(conn, password_type, password)
                else:
                    print("密码类型和密码不能为空")
            
            elif choice == '4':
                password_type = input("请输入密码类型: ").strip()
                password = input("请输入要验证的密码: ").strip()
                
                if password_type and password:
                    verify_password(conn, password_type, password)
                else:
                    print("密码类型和密码不能为空")
            
            elif choice == '5':
                print("退出程序")
                break
            
            else:
                print("无效选择，请重新输入")
    
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"发生错误: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()


