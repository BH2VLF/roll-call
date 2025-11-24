#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
更新包生成脚本 - 创建软件更新包
"""

import os
import sys
import json
import hashlib
import zipfile
from pathlib import Path
import shutil
from datetime import datetime

def get_file_hash(file_path):
    """计算文件的MD5哈希值"""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def get_version_info():
    """从代码中获取版本信息"""
    version = "1.0.5"
    try:
        with open('roll_call_app.py', 'r', encoding='utf-8') as f:
            content = f.read()
            for line in content.split('\n'):
                if 'CLIENT_VERSION =' in line:
                    version = line.split('=')[1].strip().strip('"\'')
                    break
    except:
        pass
    return version

def create_update_info(version, package_path):
    """创建更新信息文件"""
    update_info = {
        "version": version,
        "release_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "package_file": os.path.basename(package_path),
        "package_size": os.path.getsize(package_path),
        "package_hash": get_file_hash(package_path),
        "description": "点名软件更新包",
        "changes": [
            "修复主控呼号检查功能",
            "优化数据同步消息显示",
            "修复服务器连接配置"
        ],
        "min_version": "1.0.0",  # 支持更新的最低版本
        "install_instructions": [
            "1. 下载更新包",
            "2. 运行更新程序或手动替换文件",
            "3. 重启软件"
        ]
    }
    
    return update_info

def create_update_package():
    """创建更新包"""
    version = get_version_info()
    print(f"当前版本: {version}")
    
    # 创建更新包目录
    update_dir = Path("server/update_packages")
    update_dir.mkdir(parents=True, exist_ok=True)
    
    # 更新包文件名
    package_name = f"roll_call_app_update_{version}.zip"
    package_path = update_dir / package_name
    
    # 需要包含在更新包中的文件
    files_to_include = [
        "roll_call_app.exe",  # 根目录exe（常见）
        "dist/roll_call_app.exe",  # 直接位于 dist 根目录的 exe
        "dist/roll_call_app/roll_call_app.exe",  # 某些构建布局
        "roll_call_app.py",
        "app_config.ini",
        "tmp/build_exe.py",
        "tmp/create_update_package.py"
    ]
    
    # 创建更新包
    print("正在创建更新包...")
    with zipfile.ZipFile(package_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in files_to_include:
            if Path(file_path).exists():
                zipf.write(file_path, os.path.basename(file_path))
                print(f"✓ 添加文件: {file_path}")
    
    # 创建更新信息
    update_info = create_update_info(version, package_path)
    
    # 保存更新信息
    info_file = update_dir / f"update_info_{version}.json"
    with open(info_file, 'w', encoding='utf-8') as f:
        json.dump(update_info, f, indent=2, ensure_ascii=False)
    
    print(f"✓ 更新包创建成功: {package_path}")
    print(f"✓ 更新信息文件: {info_file}")
    
    return update_info

def create_update_server():
    """创建更新服务器脚本"""
    server_script = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
更新服务器 - 提供软件更新服务
"""

import os
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import urllib.parse

class UpdateHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        """处理GET请求"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/check_update':
            self.handle_check_update()
        elif path.startswith('/api/download_update/'):
            self.handle_download_update(path)
        else:
            self.send_error(404, "接口不存在")
    
    def handle_check_update(self):
        """检查更新接口"""
        try:
            # 获取客户端版本
            query_params = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            client_version = query_params.get('version', [''])[0]
            
            # 读取最新的更新信息
            update_dir = Path("update_packages")
            latest_info = None
            latest_version = ""
            
            for info_file in update_dir.glob("update_info_*.json"):
                with open(info_file, 'r', encoding='utf-8') as f:
                    info = json.load(f)
                    if info['version'] > latest_version:
                        latest_version = info['version']
                        latest_info = info
            
            if latest_info and latest_version > client_version:
                # 有新版本
                response = {
                    "has_update": True,
                    "latest_version": latest_version,
                    "update_info": latest_info
                }
                self.send_success(response)
            else:
                # 没有新版本
                response = {
                    "has_update": False,
                    "message": "当前已是最新版本"
                }
                self.send_success(response)
                
        except Exception as e:
            self.send_error(500, f"服务器错误: {str(e)}")
    
    def handle_download_update(self, path):
        """处理更新包下载"""
        try:
            package_name = path.split('/')[-1]
            package_path = Path("update_packages") / package_name
            
            if package_path.exists():
                self.send_response(200)
                self.send_header('Content-Type', 'application/zip')
                self.send_header('Content-Disposition', f'attachment; filename="{package_name}"')
                self.end_headers()
                
                with open(package_path, 'rb') as f:
                    self.wfile.write(f.read())
            else:
                self.send_error(404, "更新包不存在")
                
        except Exception as e:
            self.send_error(500, f"下载错误: {str(e)}")
    
    def send_success(self, data):
        """发送成功响应"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[{self.client_address[0]}] {format % args}")

def run_update_server(port=4568):
    """运行更新服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, UpdateHandler)
    print(f"更新服务器运行在端口 {port}")
    print("访问地址: http://localhost:4568/api/check_update")
    httpd.serve_forever()

if __name__ == "__main__":
    run_update_server()
'''

    with open('update_server.py', 'w', encoding='utf-8') as f:
        f.write(server_script)
    print("✓ 更新服务器脚本创建成功")

def create_update_client():
    """创建客户端更新脚本"""
    client_script = '''#!/usr/bin/env python3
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
                for line in content.split('\\n'):
                    if 'CLIENT_VERSION =' in line:
                        return line.split('=')[1].strip().strip('"\\'')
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
'''

    with open('update_client.py', 'w', encoding='utf-8') as f:
        f.write(client_script)
    print("✓ 客户端更新脚本创建成功")

def main():
    """主函数"""
    print("更新包生成程序")
    print("=" * 50)
    
    # 创建更新包
    update_info = create_update_package()
    
    # 创建更新服务器脚本
    create_update_server()
    
    # 创建客户端更新脚本
    create_update_client()
    
    print("\\n" + "=" * 50)
    print("更新包生成完成！")
    print(f"版本: {update_info['version']}")
    print(f"更新包: server/update_packages/{update_info['package_file']}")
    print("\\n使用方法:")
    print("1. 将更新包上传到服务器")
    print("2. 运行 update_server.py 启动更新服务器")
    print("3. 用户运行 update_client.py 检查并安装更新")

if __name__ == "__main__":
    main()