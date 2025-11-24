#!/usr/bin/env python3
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
