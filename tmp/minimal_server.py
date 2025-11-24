#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最小化服务器测试
用于诊断404问题
"""

from flask import Flask, render_template, jsonify
import os

# 创建Flask应用
app = Flask(__name__, template_folder='server/templates')

@app.route('/')
def index():
    return "服务器正常工作"

@app.route('/test')
def test():
    return jsonify({
        'status': 'ok',
        'message': '测试路由正常工作',
        'template_folder': app.template_folder,
        'working_directory': os.getcwd()
    })

@app.route('/admin/passwords')
def admin_passwords():
    """密码管理页面"""
    try:
        return render_template('admin_passwords.html', version='1.0.0')
    except Exception as e:
        return f"模板渲染错误: {str(e)}", 500

@app.route('/admin/update')
def admin_update():
    """版本管理页面"""
    try:
        return render_template('admin_update.html', version='1.0.0')
    except Exception as e:
        return f"模板渲染错误: {str(e)}", 500

if __name__ == '__main__':
    print("启动最小化测试服务器...")
    print(f"当前工作目录: {os.getcwd()}")
    print(f"模板文件夹: {app.template_folder}")
    print(f"模板文件夹存在: {os.path.exists(app.template_folder)}")
    
    if os.path.exists(app.template_folder):
        templates = os.listdir(app.template_folder)
        print(f"可用模板: {templates}")
    
    app.run(host='0.0.0.0', port=4567, debug=True)
