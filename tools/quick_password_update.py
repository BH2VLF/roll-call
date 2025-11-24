#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速密码更新脚本
使用方法：python quick_password_update.py
"""

import sqlite3
import hashlib
import os

def update_password_quick(password_type, new_password):
    """快速更新密码"""
    db_path = 'call_sign_history.db'
    
    if not os.path.exists(db_path):
        print(f"错误：数据库文件 {db_path} 不存在")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 计算密码哈希
        password_hash = hashlib.sha256(new_password.encode()).hexdigest()
        
        # 更新密码
        cursor.execute("""
            UPDATE api_passwords 
            SET password_hash = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE password_type = ?
        """, (password_hash, password_type))
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"✅ 成功更新 {password_type} 密码")
            return True
        else:
            print(f"❌ 密码类型 '{password_type}' 不存在")
            return False
            
    except Exception as e:
        print(f"❌ 更新密码失败: {str(e)}")
        return False
    finally:
        conn.close()

def main():
    """主函数"""
    print("快速密码更新工具")
    print("=" * 30)
    
    # 更新管理员密码
    admin_password = input("请输入新的管理员密码 (默认: admin123): ").strip()
    if not admin_password:
        admin_password = "admin123"
    
    update_password_quick('admin', admin_password)
    
    # 更新上传密码
    upload_password = input("请输入新的上传密码 (默认: upload123): ").strip()
    if not upload_password:
        upload_password = "upload123"
    
    update_password_quick('upload', upload_password)
    
    print("\n密码更新完成！")
    print("注意：修改密码后需要重启服务器才能生效。")

if __name__ == "__main__":
    main()


