#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客户端更新程序 - 自动检查和安装更新
"""

import os
import sys
import json
import requests
import zipfile
import shutil
from pathlib import Path
import subprocess

class UpdateClient:
    def __init__(self, api_base_url="http://bh2vlf.cn:4568"):
        self.api_base_url = api_base_url
        self.current_version = self.get_current_version()
    
    def get_current_version(self):
        """获取当前版本"""
        try:
            # 从代码中读取版本号
            with open('roll_call_app.py', 'r', encoding='utf-8') as f:
                content = f.read()
                for line in content.split('\n'):
                    if 'CLIENT_VERSION =' in line:
                        return line.split('=')[1].strip().strip('"\'')
        except:
            pass
        return "1.0.0"
    
    def check_update(self):
        """检查更新"""
        try:
            url = f"{self.api_base_url}/api/check_update?version={self.current_version}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data
            else:
                print(f"检查更新失败: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"检查更新时发生错误: {e}")
            return None
    
    def download_update(self, package_url, package_name):
        """下载更新包"""
        try:
            response = requests.get(package_url, stream=True, timeout=30)
            if response.status_code == 200:
                # 创建临时目录
                temp_dir = Path("temp_update")
                temp_dir.mkdir(exist_ok=True)
                
                # 保存更新包
                package_path = temp_dir / package_name
                with open(package_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                return package_path
            else:
                print(f"下载失败: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"下载更新包时发生错误: {e}")
            return None
    
    def install_update(self, package_path):
        """安装更新"""
        try:
            # 备份当前文件
            backup_dir = Path("backup")
            backup_dir.mkdir(exist_ok=True)
            
            # 解压更新包
            with zipfile.ZipFile(package_path, 'r') as zipf:
                zipf.extractall(".")
            
            print("✓ 更新安装完成")
            return True
            
        except Exception as e:
            print(f"安装更新时发生错误: {e}")
            return False
    
    def run(self):
        """运行更新检查"""
        print(f"当前版本: {self.current_version}")
        print("正在检查更新...")
        
        update_info = self.check_update()
        
        if update_info and update_info.get('has_update'):
            latest_version = update_info['latest_version']
            update_data = update_info['update_info']
            
            print(f"发现新版本: {latest_version}")
            print(f"更新描述: {update_data.get('description', '')}")
            print("更新内容:")
            for change in update_data.get('changes', []):
                print(f"  - {change}")
            
            # 询问用户是否更新
            choice = input("是否立即更新? (y/n): ").lower()
            if choice == 'y':
                print("开始下载更新包...")
                
                package_url = f"{self.api_base_url}/api/download_update/{update_data['package_file']}"
                package_path = self.download_update(package_url, update_data['package_file'])
                
                if package_path:
                    print("开始安装更新...")
                    if self.install_update(package_path):
                        print("✓ 更新安装成功，请重启软件")
                    else:
                        print("✗ 更新安装失败")
                else:
                    print("✗ 更新包下载失败")
            else:
                print("用户取消更新")
        else:
            print("当前已是最新版本")

if __name__ == "__main__":
    client = UpdateClient()
    client.run()
