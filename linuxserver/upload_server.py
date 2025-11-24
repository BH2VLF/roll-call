import os
import re
import json
import logging
import sqlite3
import uuid
import shutil
from datetime import datetime as dt, timedelta
import threading
from flask import Flask, request, jsonify, send_file, send_from_directory, render_template, redirect, url_for
import configparser
import zipfile
import io
import time
from werkzeug.utils import secure_filename
import hashlib

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('upload_server.log'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), 'templates'))

# 从配置文件加载设置
config = configparser.ConfigParser()
config.read('app_config.ini')

# 服务器设置
SERVER_HOST = config.get('Server', 'Host', fallback='0.0.0.0')
SERVER_PORT = config.getint('Server', 'Port', fallback=4567)
DEBUG_MODE = config.getboolean('Server', 'Debug', fallback=False)

# 上传设置
UPLOAD_FOLDER = config.get('Upload', 'Folder', fallback='uploads')
ALLOWED_EXTENSIONS = set(config.get('Upload', 'AllowedExtensions', fallback='db,zip').split(','))
MAX_CONTENT_LENGTH = config.getint('Upload', 'MaxSizeMB', fallback=50) * 1024 * 1024  # 转换为字节

# 数据库设置 - 使用绝对路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MASTER_DB_PATH = os.path.join(BASE_DIR, 'master_call_sign_library.db')
HISTORY_DB_PATH = MASTER_DB_PATH  # 使用主数据库
MOBILE_DB_PATH = os.path.join(BASE_DIR, 'mobile.db')

# 安全设置
ADMIN_PASSWORD = config.get('Security', 'AdminPassword', fallback='admin123')
UPLOAD_PASSWORD = config.get('Security', 'UploadPassword', fallback='upload123')

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.chmod(UPLOAD_FOLDER, 0o777)  # 设置目录权限

# 更新包设置
UPDATE_PACKAGES_DIR = "update_packages"
os.makedirs(UPDATE_PACKAGES_DIR, exist_ok=True)
os.chmod(UPDATE_PACKAGES_DIR, 0o777)

# 应用配置
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), UPLOAD_FOLDER)
app.config['STATIC_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static')
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.config['SECRET_KEY'] = os.urandom(24)

# 版本信息
VERSION = "1.08"

# 其他代码保持不变...
# [原有路由和功能代码保持不变，仅路径相关部分已适配Linux]

if __name__ == '__main__':
    # 确保数据库文件权限
    for db_file in [MASTER_DB_PATH, MOBILE_DB_PATH]:
        if os.path.exists(db_file):
            os.chmod(db_file, 0o666)
    
    logging.info(f"启动Linux版上传服务器 v{VERSION}")
    logging.info(f"服务器地址: http://{SERVER_HOST}:{SERVER_PORT}")
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=DEBUG_MODE)