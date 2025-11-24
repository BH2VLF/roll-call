#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务器调试脚本
"""

import os
import sys

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_flask_app():
    """调试Flask应用"""
    print("调试Flask应用...")
    
    try:
        # 导入服务器模块
        from server.upload_server import app
        
        print("✅ 成功导入Flask应用")
        print(f"应用名称: {app.name}")
        print(f"模板文件夹: {app.template_folder}")
        print(f"静态文件夹: {app.static_folder}")
        
        # 检查路由
        print("\n注册的路由:")
        for rule in app.url_map.iter_rules():
            print(f"  {rule.rule} -> {rule.endpoint} [{', '.join(rule.methods)}]")
        
        # 检查模板文件
        template_dir = os.path.join(os.path.dirname(__file__), 'server', 'templates')
        print(f"\n模板目录: {template_dir}")
        print(f"模板目录存在: {os.path.exists(template_dir)}")
        
        if os.path.exists(template_dir):
            templates = os.listdir(template_dir)
            print(f"模板文件: {templates}")
        
        # 检查数据库文件
        db_path = os.path.join(os.path.dirname(__file__), 'call_sign_history.db')
        print(f"\n数据库文件: {db_path}")
        print(f"数据库文件存在: {os.path.exists(db_path)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 导入Flask应用失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_template_rendering():
    """测试模板渲染"""
    print("\n测试模板渲染...")
    
    try:
        from server.upload_server import app
        
        with app.test_client() as client:
            # 测试主页
            response = client.get('/')
            print(f"主页状态码: {response.status_code}")
            
            # 测试密码管理页面
            response = client.get('/admin/passwords')
            print(f"密码管理页面状态码: {response.status_code}")
            
            if response.status_code == 200:
                print("✅ 密码管理页面可以正常访问")
                if "API密码管理" in response.get_data(as_text=True):
                    print("✅ 模板内容正确")
                else:
                    print("❌ 模板内容可能有问题")
            else:
                print(f"❌ 密码管理页面访问失败: {response.status_code}")
                print(f"响应内容: {response.get_data(as_text=True)[:200]}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试模板渲染失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("服务器调试工具")
    print("=" * 60)
    
    # 显示当前工作目录
    print(f"当前工作目录: {os.getcwd()}")
    
    # 调试Flask应用
    if debug_flask_app():
        # 测试模板渲染
        test_template_rendering()
    
    print("\n" + "=" * 60)
    print("调试完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
