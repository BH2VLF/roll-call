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
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('upload_server.log'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__, template_folder='templates')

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

# 数据库设置
MASTER_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'master_call_sign_library.db'))
HISTORY_DB_PATH = MASTER_DB_PATH  # 使用主数据库
MOBILE_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), 'mobile.db'))

# 安全设置
ADMIN_PASSWORD = config.get('Security', 'AdminPassword', fallback='admin123')

def _compare_versions(version1, version2):
    """比较两个版本号，返回1表示version1 > version2，-1表示version1 < version2，0表示相等"""
    def parse_version(version):
        # 将版本号字符串转换为数字列表，例如 "1.08" -> [1, 8]
        parts = version.split('.')
        return [int(part) for part in parts]
    
    v1_parts = parse_version(version1)
    v2_parts = parse_version(version2)
    
    # 比较每个部分
    for i in range(max(len(v1_parts), len(v2_parts))):
        v1_part = v1_parts[i] if i < len(v1_parts) else 0
        v2_part = v2_parts[i] if i < len(v2_parts) else 0
        
        if v1_part > v2_part:
            return 1
        elif v1_part < v2_part:
            return -1
    
    return 0
UPLOAD_PASSWORD = config.get('Security', 'UploadPassword', fallback='upload123')

# 清理设置 - 保留天数
BACKUP_RETENTION_DAYS = 1

# 确保上传目录存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 更新包设置
UPDATE_PACKAGES_DIR = "update_packages"
# 确保更新包目录存在
os.makedirs(UPDATE_PACKAGES_DIR, exist_ok=True)

# 应用配置
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
app.config['SECRET_KEY'] = os.urandom(24)

# 版本信息
VERSION = "1.11"

# 验证文件扩展名函数
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 验证管理员密码函数
def verify_admin_password(password):
    return password == ADMIN_PASSWORD

# 验证上传密码函数
def verify_upload_password(password):
    return password == UPLOAD_PASSWORD

# 从数据库验证密码的函数
def verify_password_from_db(password_type, input_password):
    """从主数据库验证密码"""
    try:
        # 连接主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 查询密码hash
        cursor.execute("SELECT password_hash FROM api_passwords WHERE password_type = ?", (password_type,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result:
            import hashlib
            input_hash = hashlib.sha256(input_password.encode()).hexdigest()
            return input_hash == result[0]
        return False
    except Exception as e:
        logging.error(f"从数据库验证密码失败: {str(e)}")
        # 如果数据库验证失败，回退到配置文件验证
        if password_type == 'admin':
            return input_password == ADMIN_PASSWORD
        elif password_type == 'upload':
            return input_password == UPLOAD_PASSWORD
        return False

def update_password_in_db(password_type, new_password):
    """在主数据库中更新密码"""
    try:
        import hashlib
        # 连接主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 计算新密码的哈希值
        password_hash = hashlib.sha256(new_password.encode()).hexdigest()
        
        # 更新密码
        cursor.execute("""
            UPDATE api_passwords 
            SET password_hash = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE password_type = ?
        """, (password_hash, password_type))
        
        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            logging.info(f"成功更新 {password_type} 密码")
            return True
        else:
            conn.close()
            logging.error(f"密码类型 '{password_type}' 不存在")
            return False
            
    except Exception as e:
        logging.error(f"更新密码失败: {str(e)}")
        return False

# 定期清理过期备份文件的函数
def cleanup_old_backups():
    """清理超过保留期的备份文件"""
    try:
        # 获取当前时间和保留期阈值
        now = dt.now()
        retention_threshold = now - timedelta(days=BACKUP_RETENTION_DAYS)
        
        # 获取主数据库文件名（不包含路径）
        master_db_name = os.path.basename(MASTER_DB_PATH)
        
        # 遍历uploads目录中的所有文件
        if os.path.exists(UPLOAD_FOLDER):
            for filename in os.listdir(UPLOAD_FOLDER):
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                
                # 检查是否是主数据库的备份文件
                if filename.startswith(master_db_name) and filename.endswith('.bak'):
                    try:
                        # 获取文件的修改时间
                        file_modified_time = dt.fromtimestamp(os.path.getmtime(file_path))
                        
                        # 如果文件超过保留期，则删除
                        if file_modified_time < retention_threshold:
                            os.remove(file_path)
                            logging.info(f"已删除过期备份文件: {file_path}")
                    except Exception as e:
                        logging.error(f"处理文件 {filename} 时出错: {str(e)}")
    except Exception as e:
        logging.error(f"清理过期备份文件时出错: {str(e)}")

# 启动定时清理任务
def start_cleanup_task():
    """启动定期清理任务"""
    def cleanup_task():
        while True:
            # 执行清理
            cleanup_old_backups()
            # 每24小时执行一次
            time.sleep(24 * 60 * 60)
    
    # 创建并启动后台线程
    cleanup_thread = threading.Thread(target=cleanup_task, daemon=True)
    cleanup_thread.start()
    logging.info("定期清理备份文件任务已启动")

# 启动定时清理任务
start_cleanup_task()

# 初始化设备管理数据库（使用主数据库的walkie_talkies表）
def init_equipment_database():
    """初始化设备管理数据库表"""
    try:
        # 使用主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 创建设备表（walkie_talkies）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS walkie_talkies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                brand TEXT NOT NULL,
                model TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建索引
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_walkie_talkies_brand ON walkie_talkies(brand)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_walkie_talkies_model ON walkie_talkies(model)')
        
        conn.commit()
        conn.close()
        logging.info("设备管理数据库（walkie_talkies表）初始化完成")
        
    except Exception as e:
        logging.error(f"初始化设备管理数据库时出错: {str(e)}")

# 初始化设备管理数据库
init_equipment_database()

# API路由定义
@app.route('/')
def index():
    """主页"""
    return render_template('index.html', version=VERSION)

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """文件上传页面"""
    if request.method == 'POST':
        # 检查是否有文件被上传
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        
        # 如果用户没有选择文件，浏览器会提交一个空文件
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        # 检查文件扩展名
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件类型'}), 400
        
        # 验证上传密码
        upload_password = request.form.get('password', '')
        if not verify_password_from_db('upload', upload_password):
            return jsonify({'error': '上传密码错误'}), 401
        
        # 生成唯一文件名
        timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
        original_filename = secure_filename(file.filename or 'unknown')
        file_extension = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'db'
        unique_filename = f"{timestamp}_{uuid.uuid4().hex[:8]}.{file_extension}"
        
        # 保存文件
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # 处理上传的文件
        try:
            if file_extension == 'db':
                # 处理数据库文件
                result = process_database_file(file_path, original_filename)
            elif file_extension == 'zip':
                # 处理ZIP文件
                result = process_zip_file(file_path, original_filename)
            else:
                return jsonify({'error': '不支持的文件类型'}), 400
            
            return jsonify(result)
            
        except Exception as e:
            logging.error(f"处理文件时出错: {str(e)}")
            return jsonify({'error': f'处理文件时出错: {str(e)}'}), 500
    
    return render_template('upload.html')

@app.route('/upload_query')
def upload_query():
    """呼号查询页面"""
    return render_template('upload_query.html')

@app.route('/api/get_current_version')
def get_current_version():
    """返回当前最新版本信息"""
    try:
        current_version_file = os.path.join(UPDATE_PACKAGES_DIR, 'current_version.json')
        
        if not os.path.exists(current_version_file):
            return jsonify({
                'success': True,
                'current_version': '',
                'message': '暂无版本信息'
            })
        
        with open(current_version_file, 'r', encoding='utf-8') as f:
            version_info = json.load(f)
        
        return jsonify({
            'success': True,
            'current_version': version_info.get('version', ''),
            'message': '获取成功'
        })
        
    except Exception as e:
        logging.error(f"获取当前版本失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_update_info')
def get_update_info():
    """返回所有更新版本信息"""
    try:
        # 检查更新包目录
        if not os.path.exists(UPDATE_PACKAGES_DIR):
            return jsonify({'versions': []})
        
        # 获取所有更新信息文件
        versions = []
        for filename in os.listdir(UPDATE_PACKAGES_DIR):
            if filename.startswith('update_info_') and filename.endswith('.json'):
                file_path = os.path.join(UPDATE_PACKAGES_DIR, filename)
                with open(file_path, 'r', encoding='utf-8') as f:
                    version_info = json.load(f)
                    versions.append(version_info)
        
        # 按版本号排序（降序）
        versions.sort(key=lambda x: x.get('version', '0'), reverse=True)
        
        return jsonify({
            'success': True,
            'versions': versions
        })
        
    except Exception as e:
        logging.error(f"获取更新信息失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_database_version')
def get_database_version():
    """返回数据库版本信息（基于文件修改时间）"""
    try:
        if not os.path.exists(MASTER_DB_PATH):
            logging.warning(f"主数据库不存在: {MASTER_DB_PATH}")
            return jsonify({'error': '主数据库不存在'}), 404
            
        last_modified = dt.fromtimestamp(os.path.getmtime(MASTER_DB_PATH)).isoformat()
        logging.info(f"返回数据库版本时间: {last_modified}")
        return jsonify({
            'version': last_modified,
            'last_updated': last_modified,
            'db_path': MASTER_DB_PATH
        })
    except Exception as e:
        logging.error(f"获取数据库版本失败: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/master_database/search')
def search_master_database():
    """查询主数据库中的呼号信息"""
    try:
        call_sign = request.args.get('call_sign', '').strip()
        qth = request.args.get('qth', '').strip()
        equipment = request.args.get('equipment', '').strip()
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 20))
        
        # 验证参数
        if not any([call_sign, qth, equipment]):
            return jsonify({'error': '至少需要提供一个查询条件（呼号、地区或设备）'}), 400
        
        if page_size > 200:
            page_size = 200  # 限制最大页大小
        
        # 连接主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 构建动态查询条件
        conditions = []
        params = []
        
        if call_sign:
            conditions.append("call_sign LIKE ?")
            params.append(f'%{call_sign}%')
        
        if qth:
            conditions.append("qth LIKE ?")
            params.append(f'%{qth}%')
        
        if equipment:
            conditions.append("equipment LIKE ?")
            params.append(f'%{equipment}%')
        
        where_clause = " AND ".join(conditions)
        
        # 查询匹配的记录
        query = f"""
            SELECT call_sign, qth, equipment, power, antenna, access_method 
            FROM call_sign_library 
            WHERE {where_clause}
            ORDER BY call_sign
            LIMIT ? OFFSET ?
        """
        params.extend([page_size, (page-1)*page_size])
        
        cursor.execute(query, params)
        records = cursor.fetchall()
        
        # 获取总记录数
        count_query = f"SELECT COUNT(*) FROM call_sign_library WHERE {where_clause}"
        cursor.execute(count_query, params[:-2])  # 排除LIMIT和OFFSET参数
        total_records = cursor.fetchone()[0]
        
        conn.close()
        
        # 格式化返回结果
        formatted_records = []
        for record in records:
            formatted_records.append({
                'call_sign': record[0],
                'qth': record[1],
                'equipment': record[2],
                'power': record[3],
                'antenna': record[4],
                'access_method': record[5] if len(record) > 5 else None
            })
        
        pagination = {
            'page': page,
            'page_size': page_size,
            'total_records': total_records,
            'total_pages': (total_records + page_size - 1) // page_size if total_records > 0 else 0
        }
        
        return jsonify({
            'records': formatted_records,
            'pagination': pagination,
            'search_conditions': {
                'call_sign': call_sign,
                'qth': qth,
                'equipment': equipment
            }
        })
        
    except Exception as e:
        logging.error(f"查询数据库时出错: {str(e)}")
        logging.error(f"数据库路径: {MASTER_DB_PATH}")
        logging.error(f"数据库文件存在: {os.path.exists(MASTER_DB_PATH)}")
        return jsonify({'error': f'查询失败: {str(e)}'}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """下载文件"""
    # 如果是主数据库文件，从当前目录返回
    if filename == 'master_call_sign_library.db' and os.path.exists('master_call_sign_library.db'):
        return send_from_directory('.', filename)
    # 其他文件从上传文件夹返回
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/master_database/stats')
def get_database_stats():
    """获取数据库统计信息"""
    try:
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 获取总记录数
        cursor.execute("SELECT COUNT(*) FROM call_sign_library")
        total_records = cursor.fetchone()[0]
        
        # 获取呼号前缀统计
        cursor.execute("""
            SELECT SUBSTR(call_sign, 1, 2) as prefix, COUNT(*) as count 
            FROM call_sign_library 
            GROUP BY prefix 
            ORDER BY count DESC
        """)
        prefix_stats = cursor.fetchall()
        
        # 获取地区统计
        cursor.execute("""
            SELECT CASE 
                WHEN qth LIKE '%辽宁%' THEN '辽宁'
                WHEN qth LIKE '%山东%' THEN '山东'
                WHEN qth LIKE '%北京%' THEN '北京'
                WHEN qth LIKE '%上海%' THEN '上海'
                WHEN qth LIKE '%广东%' THEN '广东'
                ELSE '其他'
            END as region, COUNT(*) as count
            FROM call_sign_library
            GROUP BY region
            ORDER BY count DESC
        """)
        region_stats = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'total_records': total_records,
            'prefix_stats': [{'prefix': row[0], 'count': row[1]} for row in prefix_stats],
            'region_stats': [{'region': row[0], 'count': row[1]} for row in region_stats],
            'last_updated': dt.now().isoformat()
        })
        
    except Exception as e:
        logging.error(f"获取数据库统计时出错: {str(e)}")
        return jsonify({'error': f'获取统计信息失败: {str(e)}'}), 500

@app.route('/api/master_database/update', methods=['POST'])
def update_call_sign():
    """更新呼号信息"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400
            
        call_sign = data.get('call_sign', '').strip()
        qth = data.get('qth', '').strip()
        equipment = data.get('equipment', '').strip()
        power = data.get('power', '').strip()
        antenna = data.get('antenna', '').strip()
        access_method = data.get('access_method', '').strip()
        password = data.get('password', '').strip()
        
        # 验证参数
        if not call_sign:
            return jsonify({'error': '呼号不能为空'}), 400
        
        if not password:
            return jsonify({'error': '管理员密码不能为空'}), 400
        
        # 验证管理员密码
        if not verify_password_from_db('admin', password):
            return jsonify({'error': '管理员密码错误'}), 401
        
        # 连接主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 检查呼号是否存在
        cursor.execute("SELECT id FROM call_sign_library WHERE call_sign = ?", (call_sign,))
        existing_record = cursor.fetchone()
        
        if not existing_record:
            conn.close()
            return jsonify({'error': '呼号不存在'}), 404
        
        # 更新呼号信息
        cursor.execute('''
            UPDATE call_sign_library 
            SET qth = ?, equipment = ?, power = ?, antenna = ?, access_method = ?, last_updated = CURRENT_TIMESTAMP
            WHERE call_sign = ?
        ''', (qth, equipment, power, antenna, access_method, call_sign))
        
        conn.commit()
        conn.close()
        
        logging.info(f"呼号 {call_sign} 信息已更新")
        return jsonify({
            'success': True,
            'message': '呼号信息更新成功',
            'call_sign': call_sign
        })
        
    except Exception as e:
        logging.error(f"更新呼号信息时出错: {str(e)}")
        return jsonify({'error': f'更新失败: {str(e)}'}), 500

@app.route('/api/master_database/list')
def list_call_signs():
    """获取呼号列表（用于自动完成）"""
    try:
        prefix = request.args.get('prefix', '').strip()
        limit = int(request.args.get('limit', 200))
        
        if limit > 200:
            limit = 200  # 限制最大返回数量
        
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        if prefix:
            query = "SELECT DISTINCT call_sign FROM call_sign_library WHERE call_sign LIKE ? ORDER BY call_sign LIMIT ?"
            cursor.execute(query, (f'{prefix}%', limit))
        else:
            query = "SELECT DISTINCT call_sign FROM call_sign_library ORDER BY call_sign LIMIT ?"
            cursor.execute(query, (limit,))
        
        call_signs = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        return jsonify({'call_signs': call_signs})
        
    except Exception as e:
        logging.error(f"获取呼号列表时出错: {str(e)}")
        return jsonify({'error': f'获取呼号列表失败: {str(e)}'}), 500

@app.route('/api/status')
def api_status():
    """API状态检查"""
    return jsonify({
        'status': 'running',
        'version': VERSION,
        'timestamp': dt.now().isoformat()
    })

@app.route('/api/test_connection')
def test_connection():
    """API连接测试端点"""
    return jsonify({
        'success': True,
        'message': 'API连接正常',
        'version': VERSION,
        'timestamp': dt.now().isoformat()
    })

@app.route('/api/upload_call_sign_library', methods=['POST'])
def upload_call_sign_library():
    """上传呼号数据库API端点"""
    try:
        # 检查是否有文件被上传
        if 'file' not in request.files:
            return jsonify({'error': '没有选择文件'}), 400
        
        file = request.files['file']
        
        # 如果用户没有选择文件，浏览器会提交一个空文件
        if file.filename == '':
            return jsonify({'error': '没有选择文件'}), 400
        
        # 检查文件扩展名
        if not allowed_file(file.filename):
            return jsonify({'error': '不支持的文件类型'}), 400
        
        # 验证上传密码
        upload_password = request.form.get('password', '')
        if not verify_password_from_db('upload', upload_password):
            return jsonify({'error': '上传密码错误'}), 401
        
        # 生成唯一文件名
        timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
        original_filename = secure_filename(file.filename or 'unknown')
        file_extension = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'db'
        unique_filename = f"{timestamp}_{uuid.uuid4().hex[:8]}.{file_extension}"
        
        # 保存文件
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # 处理上传的文件
        try:
            if file_extension == 'db':
                # 处理数据库文件
                result = process_database_file(file_path, original_filename)
            elif file_extension == 'zip':
                # 处理ZIP文件
                result = process_zip_file(file_path, original_filename)
            else:
                return jsonify({'error': '不支持的文件类型'}), 400
            
            return jsonify(result)
            
        except Exception as e:
            logging.error(f"处理文件时出错: {str(e)}")
            return jsonify({'error': f'处理文件时出错: {str(e)}'}), 500
    
    except Exception as e:
        logging.error(f"上传呼号数据库时出错: {str(e)}")
        return jsonify({'error': f'上传失败: {str(e)}'}), 500

@app.route('/api/upload_database', methods=['POST'])
def upload_database():
    """上传数据库API端点（兼容性路由）"""
    # 重定向到 upload_call_sign_library
    return upload_call_sign_library()

@app.route('/api/client/check_update')
def check_client_update():
    """检查客户端更新"""
    try:
        # 获取客户端当前版本
        client_version = request.args.get('version', '1.0.0')
        
        # 读取服务器最新版本信息
        version_file = os.path.join(UPDATE_PACKAGES_DIR, 'current_version.json')
        if not os.path.exists(version_file):
            return jsonify({
                'update_available': False,
                'message': '没有可用的更新'
            })
        
        with open(version_file, 'r', encoding='utf-8') as f:
            version_info = json.load(f)
        
        latest_version = version_info.get('version', '1.0.0')
        

        
        # 比较版本号，只有当服务器版本比客户端版本新时才返回更新
        if _compare_versions(latest_version, client_version) > 0:
            # 读取对应的更新信息文件
            update_info_file = os.path.join(UPDATE_PACKAGES_DIR, f'update_info_{latest_version}.json')
            release_notes = ""
            file_size = 0
            
            if os.path.exists(update_info_file):
                with open(update_info_file, 'r', encoding='utf-8') as f:
                    update_info = json.load(f)
                    release_notes = update_info.get('changes', '')
                    file_size = update_info.get('file_size', 0)
            
            return jsonify({
                'update_available': True,
                'latest_version': latest_version,
                'download_url': f'/api/client/download_update',
                'release_notes': release_notes,
                'file_size': file_size,
                'timestamp': version_info.get('timestamp', '')
            })
        else:
            return jsonify({
                'update_available': False,
                'message': '当前已是最新版本'
            })
        
    except Exception as e:
        logging.error(f"检查更新时出错: {str(e)}")
        return jsonify({
            'update_available': False,
            'error': str(e)
        }), 500

@app.route('/api/client/create_update_package', methods=['POST'])
def create_update_package():
    """创建客户端升级包"""
    try:
        # 验证管理员密码
        admin_password = request.form.get('password', '')
        if not verify_password_from_db('admin', admin_password):
            return jsonify({'status': 'error', 'message': '管理员密码错误'}), 401
        
        # 检查是否有文件被上传
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': '没有选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'status': 'error', 'message': '没有选择文件'}), 400
        
        # 检查文件扩展名
        if not file.filename or not file.filename.lower().endswith('.exe'):
            return jsonify({'status': 'error', 'message': '只支持.exe文件'}), 400
        
        # 获取版本信息
        version = request.form.get('version', '1.0.0')
        release_notes = request.form.get('release_notes', '')
        
        # 确保更新包目录存在
        os.makedirs(UPDATE_PACKAGES_DIR, exist_ok=True)
        
        # 生成唯一文件名
        timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"client_update_{version}_{timestamp}.zip"
        zip_path = os.path.join(UPDATE_PACKAGES_DIR, zip_filename)
        
        # 创建zip文件
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # 添加exe文件
            zipf.writestr(file.filename or 'update.exe', file.read())
        
        # 创建版本信息文件
        version_info = {
            'version': version,
            'file_name': zip_filename,
            'file_size': os.path.getsize(zip_path),
            'release_notes': release_notes,
            'timestamp': dt.now().isoformat()
        }
        
        version_file = os.path.join(UPDATE_PACKAGES_DIR, 'version_info.json')
        with open(version_file, 'w', encoding='utf-8') as f:
            json.dump(version_info, f, ensure_ascii=False, indent=2)
        
        logging.info(f"更新包创建成功: {version}")
        return jsonify({'status': 'success', 'message': '更新包创建成功'})
        
    except Exception as e:
        logging.error(f"创建更新包时出错: {str(e)}")
        return jsonify({'status': 'error', 'message': '创建更新包失败'}), 500

@app.route('/api/client/download_update')
@app.route('/api/client/download_update/<filename>')
def download_client_update(filename=None):
    """下载客户端更新包"""
    try:
        if filename:
            # 如果指定了文件名，直接下载该文件
            file_path = os.path.join(UPDATE_PACKAGES_DIR, filename)
            if os.path.exists(file_path):
                return send_from_directory(UPDATE_PACKAGES_DIR, filename, as_attachment=True)
            else:
                return jsonify({'error': '指定的更新文件不存在'}), 404
        else:
            # 如果没有指定文件名，从版本信息文件获取
            version_file = os.path.join(UPDATE_PACKAGES_DIR, 'version_info.json')
            if not os.path.exists(version_file):
                return jsonify({'error': '更新包不存在'}), 404
            
            with open(version_file, 'r', encoding='utf-8') as f:
                version_info = json.load(f)
            
            update_file = version_info.get('update_file', '')
            if not update_file or not os.path.exists(os.path.join(UPDATE_PACKAGES_DIR, update_file)):
                return jsonify({'error': '更新文件不存在'}), 404
            
            return send_from_directory(UPDATE_PACKAGES_DIR, update_file, as_attachment=True)
        
    except Exception as e:
        logging.error(f"下载更新包时出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/client/upload_update', methods=['POST'])
def upload_client_update():
    """上传客户端更新包"""
    try:
        # 验证管理员密码
        password = request.form.get('password', '')
        if not verify_password_from_db('admin', password):
            return jsonify({'status': 'error', 'message': '管理员密码错误'}), 401
        
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': '未选择文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'status': 'error', 'message': '未选择文件'}), 400
        
        if not file.filename or not file.filename.endswith('.zip'):
            return jsonify({'status': 'error', 'message': '只支持zip格式更新包'}), 400
        
        # 保存文件
        filename = secure_filename(file.filename or 'update.zip')
        file_path = os.path.join(UPDATE_PACKAGES_DIR, filename)
        file.save(file_path)
        
        logging.info(f"更新包上传成功: {filename}")
        return jsonify({'status': 'success', 'message': '更新包上传成功'})
        
    except Exception as e:
        logging.error(f"上传更新包出错: {str(e)}")
        return jsonify({'status': 'error', 'message': '上传更新包失败'}), 500

@app.route('/api/client/update_info', methods=['POST'])
def update_client_info():
    """更新客户端版本信息"""
    try:
        # 验证管理员密码
        password = request.form.get('password', '')
        if not verify_password_from_db('admin', password):
            return jsonify({'status': 'error', 'message': '管理员密码错误'}), 401
        
        version = request.form.get('version', '').strip()
        package_file = request.form.get('package_file', '').strip()
        description = request.form.get('description', '').strip()
        changes = request.form.get('changes', '').strip()
        
        if not version or not package_file:
            return jsonify({'status': 'error', 'message': '版本号和包文件名不能为空'}), 400
        
        # 创建更新信息
        update_info = {
            'version': version,
            'package_file': package_file,
            'description': description,
            'changes': [change.strip() for change in changes.split('\n') if change.strip()],
            'timestamp': dt.now().isoformat()
        }
        
        # 保存更新信息
        update_info_file = os.path.join(UPDATE_PACKAGES_DIR, f"update_info_{version}.json")
        with open(update_info_file, 'w', encoding='utf-8') as f:
            json.dump(update_info, f, ensure_ascii=False, indent=2)
        
        # 更新当前版本
        current_version_file = os.path.join(UPDATE_PACKAGES_DIR, 'current_version.json')
        with open(current_version_file, 'w', encoding='utf-8') as f:
            json.dump({'version': version}, f, ensure_ascii=False, indent=2)
        
        logging.info(f"版本信息更新成功: {version}")
        return jsonify({'status': 'success', 'message': '版本信息更新成功'})
        
    except Exception as e:
        logging.error(f"更新版本信息出错: {str(e)}")
        return jsonify({'status': 'error', 'message': '版本信息更新失败'}), 500

@app.route('/api/client/update_info')
def get_client_update_info():
    """获取客户端更新信息（用于管理页面）"""
    try:
        version_file = os.path.join(UPDATE_PACKAGES_DIR, 'version_info.json')
        if not os.path.exists(version_file):
            return jsonify({
                'version': '',
                'release_notes': '',
                'timestamp': '',
                'update_file': ''
            })
        
        with open(version_file, 'r', encoding='utf-8') as f:
            version_info = json.load(f)
        
        return jsonify(version_info)
        
    except Exception as e:
        logging.error(f"获取更新信息时出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/mobile_roll_call')
def mobile_roll_call():
    """手机点名页面"""
    return render_template('mobile_roll_call.html', version=VERSION)

@app.route('/api/mobile_roll_call/clear_database', methods=['POST'])
def clear_mobile_roll_call_database():
    """清空手机点名数据库（保留表结构）"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 获取所有手机点名表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
        tables = cursor.fetchall()
        
        # 清空所有手机点名记录表
        for table in tables:
            cursor.execute(f'DELETE FROM {table[0]}')
        
        conn.commit()
        conn.close()
        
        logging.info("手机点名数据库已清空")
        return jsonify({
            'success': True,
            'message': '手机点名数据库已清空'
        })
        
    except Exception as e:
        logging.error(f"清空数据库失败: {e}")
        return jsonify({'error': '清空数据库失败'}), 500

@app.route('/api/mobile_roll_call/delete_tables', methods=['POST'])
def delete_mobile_roll_call_tables():
    """删除手机点名表（点名结束后使用）"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 获取所有手机点名表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
        tables = cursor.fetchall()
        
        deleted_tables = []
        
        # 删除所有手机点名表
        for table in tables:
            table_name = table[0]
            cursor.execute(f'DROP TABLE IF EXISTS {table_name}')
            deleted_tables.append(table_name)
        
        conn.commit()
        conn.close()
        
        logging.info(f"已删除手机点名表: {deleted_tables}")
        return jsonify({
            'success': True,
            'message': f'已删除 {len(deleted_tables)} 个点名表',
            'deleted_tables': deleted_tables
        })
        
    except Exception as e:
        logging.error(f"删除点名表失败: {e}")
        return jsonify({'error': f'删除点名表失败: {str(e)}'}), 500

@app.route('/api/mobile_roll_call/check_data_before_delete', methods=['GET'])
def check_mobile_roll_call_data_before_delete():
    """检查点名数据，在删除前提醒用户"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 获取所有手机点名表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
        tables = cursor.fetchall()
        
        table_stats = []
        total_records = 0
        
        # 统计每个表的记录数
        for table in tables:
            table_name = table[0]
            cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
            record_count = cursor.fetchone()[0]
            table_stats.append({
                'table_name': table_name,
                'record_count': record_count
            })
            total_records += record_count
        
        conn.close()
        
        return jsonify({
            'success': True,
            'has_data': total_records > 0,
            'total_records': total_records,
            'table_count': len(tables),
            'table_stats': table_stats,
            'warning_message': f'当前有 {total_records} 条点名记录，删除后将无法恢复。请先导出数据！' if total_records > 0 else '没有点名记录'
        })
        
    except Exception as e:
        logging.error(f"检查点名数据失败: {e}")
        return jsonify({'error': f'检查数据失败: {str(e)}'}), 500

@app.route('/api/mobile_roll_call/create_table', methods=['POST'])
def create_mobile_roll_call_table():
    """创建新的手机点名表"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 生成带时间戳的表名
        timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
        table_name = f"mobile_roll_call_records_{timestamp}"
        
        # 创建新的点名记录表
        cursor.execute(f'''
            CREATE TABLE IF NOT EXISTS {table_name} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ranking TEXT,
                current_time TEXT,
                call_sign TEXT NOT NULL,
                qth TEXT,
                equipment TEXT,
                power TEXT,
                antenna TEXT,
                remarks TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                table_name TEXT DEFAULT '{table_name}'
            )
        ''')
        
        conn.commit()
        conn.close()
        
        logging.info(f"创建新的手机点名表: {table_name}")
        
        return jsonify({
            'success': True,
            'message': '点名表创建成功',
            'table_name': table_name,
            'timestamp': timestamp
        })
        
    except Exception as e:
        logging.error(f"创建点名表失败: {str(e)}")
        return jsonify({'error': f'创建点名表失败: {str(e)}'}), 500

@app.route('/api/mobile_roll_call/list_tables', methods=['GET'])
def list_mobile_roll_call_tables():
    """获取所有手机点名表列表"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 获取所有手机点名表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%' ORDER BY name DESC")
        tables = cursor.fetchall()
        
        conn.close()
        
        table_list = [table[0] for table in tables]
        
        return jsonify({
            'success': True,
            'tables': table_list,
            'count': len(table_list)
        })
        
    except Exception as e:
        logging.error(f"获取点名表列表失败: {str(e)}")
        return jsonify({'error': f'获取点名表列表失败: {str(e)}'}), 500

@app.route('/api/mobile_roll_call/records/<table_name>', methods=['GET'])
def get_mobile_roll_call_records(table_name):
    """获取特定点名表的记录"""
    try:
        # 验证表名格式
        if not table_name.startswith('mobile_roll_call_records_'):
            return jsonify({'error': '无效的表名格式'}), 400
        
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name = ?", (table_name,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': '点名表不存在'}), 404
        
        # 获取分页参数
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 50))
        
        if page_size > 200:
            page_size = 200
        
        # 查询记录
        cursor.execute(f'''
            SELECT ranking, current_time, call_sign, qth, equipment, power, antenna, 
                   timestamp, ip_address
            FROM {table_name} 
            ORDER BY timestamp DESC
            LIMIT ? OFFSET ?
        ''', (page_size, (page-1)*page_size))
        
        records = cursor.fetchall()
        
        # 获取总记录数
        cursor.execute(f'SELECT COUNT(*) FROM {table_name}')
        total_records = cursor.fetchone()[0]
        
        conn.close()
        
        # 格式化返回结果
        formatted_records = []
        for record in records:
            formatted_records.append({
                'ranking': record[0],
                'current_time': record[1],
                'call_sign': record[2],
                'qth': record[3],
                'equipment': record[4],
                'power': record[5],
                'antenna': record[6],
                'timestamp': record[7],
                'ip_address': record[8]
            })
        
        pagination = {
            'page': page,
            'page_size': page_size,
            'total_records': total_records,
            'total_pages': (total_records + page_size - 1) // page_size if total_records > 0 else 0
        }
        
        return jsonify({
            'success': True,
            'table_name': table_name,
            'records': formatted_records,
            'pagination': pagination
        })
        
    except Exception as e:
        logging.error(f"获取点名记录失败: {str(e)}")
        return jsonify({'error': f'获取点名记录失败: {str(e)}'}), 500

@app.route('/api/mobile_roll_call/export_csv', methods=['GET'])
def export_mobile_roll_call_csv():
    """导出手机点名记录为CSV文件"""
    try:
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 获取所有手机点名表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
        tables = cursor.fetchall()
        
        # 查询所有点名记录（不包含IP地址、点名表名称和记录时间）
        all_records = []
        for table in tables:
            cursor.execute(f'''
                SELECT ranking, call_sign, qth, equipment, power, antenna, current_time
                FROM {table[0]} 
                ORDER BY current_time DESC
            ''')
            records = cursor.fetchall()
            all_records.extend(records)
        
        conn.close()
        
        # 创建CSV内容
        import csv
        import io
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 写入表头（确认时间移动到天馈后面）
        writer.writerow(['名次', '呼号', 'QTH', '设备', '功率', '天馈', '确认时间'])
        
        # 写入数据
        for record in all_records:
            writer.writerow(record)
        
        # 创建响应
        from flask import Response
        response = Response(output.getvalue(), mimetype='text/csv')
        response.headers['Content-Disposition'] = 'attachment; filename=mobile_roll_call_records.csv'
        
        return response
        
    except Exception as e:
        logging.error(f"导出CSV失败: {e}")
        return jsonify({'error': '导出失败'}), 500

@app.route('/api/mobile_roll_call', methods=['POST'])
def api_mobile_roll_call():
    """手机点名API接口"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据不能为空'}), 400
            
        ranking = data.get('ranking', '').strip()
        current_time = data.get('currentTime', '').strip()
        call_sign = data.get('callSign', '').strip()
        qth = data.get('qth', '').strip()
        equipment = data.get('equipment', '').strip()
        power = data.get('power', '').strip()
        antenna = data.get('antenna', '').strip()
        table_name = data.get('table_name', '').strip()  # 新增：指定点名表
        
        # 验证必填字段
        if not call_sign:
            return jsonify({'error': '呼号不能为空'}), 400
        
        if not qth:
            return jsonify({'error': 'QTH位置信息不能为空'}), 400
        
        if not equipment:
            return jsonify({'error': '设备型号不能为空'}), 400
        
        # 连接mobile数据库
        conn = sqlite3.connect(MOBILE_DB_PATH)
        cursor = conn.cursor()
        
        # 如果未指定表名，使用默认逻辑
        if not table_name:
            # 获取当前时间戳用于表名
            timestamp = dt.now().strftime("%Y%m%d_%H%M%S")
            table_name = f"mobile_roll_call_records_{timestamp}"
            
            # 检查是否已有表存在
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
            existing_tables = cursor.fetchall()
            
            # 如果没有表存在，创建新表；否则使用最新的表
            if not existing_tables:
                # 创建带时间戳的点名记录表
                cursor.execute(f'''
                    CREATE TABLE IF NOT EXISTS {table_name} (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ranking TEXT,
                        current_time TEXT,
                        call_sign TEXT NOT NULL,
                        qth TEXT,
                        equipment TEXT,
                        power TEXT,
                        antenna TEXT,
                        access_method TEXT,
                        remarks TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        ip_address TEXT,
                        table_name TEXT DEFAULT '{table_name}'
                    )
                ''')
                current_table = table_name
            else:
                # 使用最新的表
                current_table = existing_tables[-1][0]
        else:
            # 使用指定的表名
            current_table = table_name
            # 确保表存在
            cursor.execute(f'''
                CREATE TABLE IF NOT EXISTS {current_table} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ranking TEXT,
                    current_time TEXT,
                    call_sign TEXT NOT NULL,
                    qth TEXT,
                    equipment TEXT,
                    power TEXT,
                    antenna TEXT,
                    remarks TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ip_address TEXT,
                    table_name TEXT DEFAULT '{current_table}'
                )
            ''')
        
        # 强制使用客户端传入的ranking值（不做任何修改或转换）
        ip_address = request.remote_addr
        access_method = data.get('access_method', '').strip()
        
        # 直接使用原始ranking值插入数据库（保持原样）
        cursor.execute(f'''
            INSERT INTO {current_table} (ranking, current_time, call_sign, qth, equipment, power, antenna, access_method, ip_address)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ranking, current_time, call_sign, qth, equipment, power, antenna, access_method, ip_address))
        
        # 确保返回完全相同的ranking值
        message = f'点名成功！使用自定义名次：{ranking}'
        returned_ranking = ranking
        
        conn.commit()
        conn.close()
        
        # 同步呼号信息到主数据库（包含接入方式）
        sync_to_master_database(call_sign, qth, equipment, power, antenna, access_method)
        
        logging.info(f"手机点名记录: 呼号={call_sign}, QTH={qth}, 设备={equipment}, IP={ip_address}, 表={current_table}, 名次={ranking}")
        
        return jsonify({
            'status': 'success',
            'message': message,
            'data': {
                'ranking': ranking,
                'current_time': current_time,
                'call_sign': call_sign,
                'qth': qth,
                'equipment': equipment,
                'power': power,
                'antenna': antenna,
                'access_method': access_method,
                'timestamp': dt.now().isoformat(),
                'table_name': current_table,
                'original_ranking': ranking
            }
        })
        
    except Exception as e:
        logging.error(f"手机点名API出错: {str(e)}")
        return jsonify({'error': f'点名失败: {str(e)}'}), 500

@app.route('/equipment')
def equipment_management():
    """设备管理页面"""
    return render_template('equipment.html', version=VERSION)

@app.route('/api/equipment', methods=['GET', 'POST', 'DELETE', 'PUT'])
def equipment_api():
    """设备管理API（使用主数据库的walkie_talkies表）"""
    try:
        if request.method == 'GET':
            # 获取设备列表
            password = request.args.get('password', '')
            if not verify_password_from_db('admin', password):
                return jsonify({'error': '管理员密码错误'}), 401
            
            # 连接主数据库
            conn = sqlite3.connect(MASTER_DB_PATH)
            cursor = conn.cursor()
            
            # 查询所有设备（只查询brand和model字段）
            try:
                cursor.execute('SELECT brand, model FROM walkie_talkies ORDER BY brand, model')
                equipment_data = cursor.fetchall()
                
                # 格式化设备数据，使用brand+model作为唯一标识
                equipment_list = []
                for index, item in enumerate(equipment_data):
                    equipment_list.append({
                        'id': index + 1,  # 使用序号作为临时ID
                        'brand': item[0],
                        'model': item[1],
                        'created_at': ''  # 表中没有创建时间字段
                    })
            except sqlite3.OperationalError as e:
                logging.error(f"查询设备表失败: {str(e)}")
                equipment_list = []
            finally:
                conn.close()
            
            return jsonify(equipment_list)
            
        elif request.method == 'POST':
            # 添加设备
            password = request.form.get('password', '')
            if not verify_password_from_db('admin', password):
                return jsonify({'error': '管理员密码错误'}), 401
            
            brand = request.form.get('brand', '').strip()
            model = request.form.get('model', '').strip()
            
            if not brand or not model:
                return jsonify({'error': '品牌和型号不能为空'}), 400
            
            # 连接主数据库
            conn = sqlite3.connect(MASTER_DB_PATH)
            cursor = conn.cursor()
            
            # 检查设备是否已存在
            cursor.execute('SELECT brand, model FROM walkie_talkies WHERE brand = ? AND model = ?', (brand, model))
            existing_equipment = cursor.fetchone()
            
            if existing_equipment:
                conn.close()
                return jsonify({'error': '该设备已存在'}), 400
            
            # 插入新设备
            cursor.execute('INSERT INTO walkie_talkies (brand, model) VALUES (?, ?)', (brand, model))
            equipment_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return jsonify({
                'message': '设备添加成功',
                'equipment_id': equipment_id
            })
            
        elif request.method == 'DELETE':
            # 删除设备（基于brand和model）
            password = request.form.get('password', '')
            if not verify_password_from_db('admin', password):
                return jsonify({'error': '管理员密码错误'}), 401
            
            brand = request.form.get('brand', '').strip()
            model = request.form.get('model', '').strip()
            
            if not brand or not model:
                return jsonify({'error': '品牌和型号不能为空'}), 400
            
            # 连接主数据库
            conn = sqlite3.connect(MASTER_DB_PATH)
            cursor = conn.cursor()
            
            # 检查设备是否存在
            cursor.execute('SELECT brand, model FROM walkie_talkies WHERE brand = ? AND model = ?', (brand, model))
            existing_equipment = cursor.fetchone()
            
            if not existing_equipment:
                conn.close()
                return jsonify({'error': '设备不存在'}), 404
            
            # 删除设备
            cursor.execute('DELETE FROM walkie_talkies WHERE brand = ? AND model = ?', (brand, model))
            conn.commit()
            conn.close()
            
            return jsonify({
                'message': '设备删除成功'
            })
        
        elif request.method == 'PUT':
            # 修改设备（基于brand和model）
            password = request.form.get('password', '')
            if not verify_password_from_db('admin', password):
                return jsonify({'error': '管理员密码错误'}), 401
            
            old_brand = request.form.get('old_brand', '').strip()
            old_model = request.form.get('old_model', '').strip()
            new_brand = request.form.get('new_brand', '').strip()
            new_model = request.form.get('new_model', '').strip()
            
            if not old_brand or not old_model:
                return jsonify({'error': '原品牌和型号不能为空'}), 400
            if not new_brand or not new_model:
                return jsonify({'error': '新品牌和型号不能为空'}), 400
            
            # 连接主数据库
            conn = sqlite3.connect(MASTER_DB_PATH)
            cursor = conn.cursor()
            
            # 检查原设备是否存在
            cursor.execute('SELECT brand, model FROM walkie_talkies WHERE brand = ? AND model = ?', (old_brand, old_model))
            existing_equipment = cursor.fetchone()
            
            if not existing_equipment:
                conn.close()
                return jsonify({'error': '设备不存在'}), 404
            
            # 检查新设备是否已存在（排除自身）
            cursor.execute('SELECT brand, model FROM walkie_talkies WHERE brand = ? AND model = ? AND (brand != ? OR model != ?)', 
                          (new_brand, new_model, old_brand, old_model))
            duplicate_equipment = cursor.fetchone()
            
            if duplicate_equipment:
                conn.close()
                return jsonify({'error': '该设备已存在'}), 400
            
            # 更新设备信息
            cursor.execute('''
                UPDATE walkie_talkies 
                SET brand = ?, model = ?, updated_at = CURRENT_TIMESTAMP 
                WHERE brand = ? AND model = ?
            ''', (new_brand, new_model, old_brand, old_model))
            conn.commit()
            conn.close()
            
            return jsonify({
                'message': '设备修改成功'
            })
            
    except Exception as e:
        logging.error(f"设备管理API出错: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/options/equipment', methods=['GET'])
def get_equipment_options():
    """获取设备选项列表"""
    try:
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 从呼号库中获取设备选项
        cursor.execute("SELECT DISTINCT equipment FROM call_sign_library WHERE equipment IS NOT NULL AND equipment != '' ORDER BY equipment")
        equipment_options = [row[0] for row in cursor.fetchall()]
        
        # 从设备表中获取设备选项
        cursor.execute("SELECT DISTINCT brand, model FROM walkie_talkies ORDER BY brand, model")
        walkie_talkies_options = [f"{row[0]} {row[1]}" for row in cursor.fetchall()]
        
        # 合并并去重
        all_options = list(set(equipment_options + walkie_talkies_options))
        all_options.sort()
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'options': all_options
        })
        
    except Exception as e:
        logging.error(f"获取设备选项失败: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/options/power', methods=['GET'])
def get_power_options():
    """获取功率选项列表"""
    try:
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT power FROM call_sign_library WHERE power IS NOT NULL AND power != '' ORDER BY power")
        power_options = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'options': power_options
        })
        
    except Exception as e:
        logging.error(f"获取功率选项失败: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/options/antenna', methods=['GET'])
def get_antenna_options():
    """获取天馈选项列表"""
    try:
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT antenna FROM call_sign_library WHERE antenna IS NOT NULL AND antenna != '' ORDER BY antenna")
        antenna_options = [row[0] for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'options': antenna_options
        })
        
    except Exception as e:
        logging.error(f"获取天馈选项失败: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/options/access_method', methods=['GET'])
def get_access_method_options():
    """获取接入方式选项列表"""
    try:
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT DISTINCT access_method FROM call_sign_library WHERE access_method IS NOT NULL AND access_method != '' ORDER BY access_method")
        access_method_options = [row[0] for row in cursor.fetchall()]
        
        # 如果没有数据，提供一些默认选项
        if not access_method_options:
            access_method_options = ['UHF', 'VHF', 'HF', '数字模式', '卫星通信', '互联网']
        
        conn.close()
        
        return jsonify({
            'status': 'success',
            'options': access_method_options
        })
        
    except Exception as e:
        logging.error(f"获取接入方式选项失败: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/admin/update', methods=['GET', 'POST'])
def admin_update():
    """管理员版本管理页面"""
    # 获取当前版本信息
    latest_version = ''
    latest_info = {}
    
    current_version_file = os.path.join(UPDATE_PACKAGES_DIR, 'current_version.json')
    if os.path.exists(current_version_file):
        with open(current_version_file, 'r', encoding='utf-8') as f:
            current_version_data = json.load(f)
            latest_version = current_version_data.get('version', '')
            
            # 获取对应的更新信息
            update_info_file = os.path.join(UPDATE_PACKAGES_DIR, f'update_info_{latest_version}.json')
            if os.path.exists(update_info_file):
                with open(update_info_file, 'r', encoding='utf-8') as f:
                    latest_info = json.load(f)
    
    if request.method == 'POST':
        # 验证管理员密码
        admin_password = request.form.get('admin_password', '')
        if not verify_password_from_db('admin', admin_password):
            return jsonify({'error': '管理员密码错误'}), 401
        
        action = request.form.get('action', '')
        
        if action == 'update_version':
            # 更新版本信息
            version = request.form.get('version', '')
            release_notes = request.form.get('release_notes', '')
            
            if not version:
                return jsonify({'error': '版本号不能为空'}), 400
            
            version_info = {
                'version': version,
                'release_notes': release_notes,
                'timestamp': dt.now().isoformat()
            }
            
            # 如果有上传文件，处理文件
            if 'update_file' in request.files:
                file = request.files['update_file']
                if file and file.filename:
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(UPDATE_PACKAGES_DIR, filename)
                    file.save(file_path)
                    
                    # 获取文件大小
                    file_size = os.path.getsize(file_path)
                    version_info['update_file'] = filename
                    version_info['file_size'] = str(file_size)
            
            # 保存版本信息
            version_file = os.path.join(UPDATE_PACKAGES_DIR, 'version_info.json')
            with open(version_file, 'w', encoding='utf-8') as f:
                json.dump(version_info, f, ensure_ascii=False, indent=2)
            
            return jsonify({'success': True, 'message': '版本信息更新成功'})
    
    return render_template('admin_update.html', latest_version=latest_version, latest_info=latest_info)

@app.route('/admin/passwords', methods=['GET', 'POST'])
def admin_passwords():
    """管理员密码管理页面"""
    logging.info(f"访问密码管理页面，方法: {request.method}")
    logging.info(f"当前工作目录: {os.getcwd()}")
    logging.info(f"模板目录: {app.template_folder}")
    
    if request.method == 'POST':
        # 验证管理员密码
        admin_password = request.form.get('admin_password', '')
        if not verify_password_from_db('admin', admin_password):
            return jsonify({'error': '管理员密码错误'}), 401
        
        action = request.form.get('action', '')
        
        if action == 'update_admin_password':
            # 更新管理员密码
            new_password = request.form.get('new_admin_password', '')
            if not new_password:
                return jsonify({'error': '新密码不能为空'}), 400
            
            if update_password_in_db('admin', new_password):
                return jsonify({'success': True, 'message': '管理员密码更新成功'})
            else:
                return jsonify({'error': '管理员密码更新失败'}), 500
        
        elif action == 'update_upload_password':
            # 更新上传密码
            new_password = request.form.get('new_upload_password', '')
            if not new_password:
                return jsonify({'error': '新密码不能为空'}), 400
            
            if update_password_in_db('upload', new_password):
                return jsonify({'success': True, 'message': '上传密码更新成功'})
            else:
                return jsonify({'error': '上传密码更新失败'}), 500
    
    return render_template('admin_passwords.html', version=VERSION)

@app.route('/test')
def test_route():
    """测试路由"""
    return jsonify({
        'status': 'ok',
        'message': '服务器正常工作',
        'version': VERSION,
        'working_directory': os.getcwd(),
        'template_folder': app.template_folder
    })

# 数据库处理函数
def process_database_file(file_path, original_filename):
    """处理上传的数据库文件：逐条合并到主库
    - 保留上传文件于 uploads 目录
    - 备份主库 .bak
    - 对 master_call_sign_library.db 的 call_sign_library 表执行合并：
      不存在则插入，存在则更新除呼号之外的信息（qth, equipment, power, antenna）
    - 对 master_call_sign_library.db 的 walkie_talkies 表执行仅新增：
      上传库中不存在于主库的（brand, model）组合将被插入，已存在的不处理
    """
    backup_path = None
    try:
        # 如主库存在则先备份
        if os.path.exists(MASTER_DB_PATH):
            backup_path = f"{MASTER_DB_PATH}.{dt.now().strftime('%Y%m%d_%H%M%S')}.bak"
            shutil.copy2(MASTER_DB_PATH, backup_path)
            logging.info(f"已备份主数据库到: {backup_path}")

        # 连接上传的数据库
        src_conn = sqlite3.connect(file_path)
        src_cursor = src_conn.cursor()

        # 连接主库
        dst_conn = sqlite3.connect(MASTER_DB_PATH)
        dst_cursor = dst_conn.cursor()

        # 确保主库存在目标表（包含access_method字段）
        dst_cursor.execute('''
        CREATE TABLE IF NOT EXISTS call_sign_library (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            call_sign TEXT UNIQUE NOT NULL,
            qth TEXT,
            equipment TEXT,
            power TEXT,
            antenna TEXT,
            access_method TEXT
        )
        ''')

        # 从上传库读取 call_sign_library 数据（包含access_method字段）
        try:
            src_cursor.execute("SELECT call_sign, qth, equipment, power, antenna, access_method FROM call_sign_library")
            records = src_cursor.fetchall()
        except Exception as e:
            src_conn.close()
            dst_conn.close()
            logging.error(f"读取上传数据库失败: {str(e)}")
            return {'error': f'上传数据库中缺少 call_sign_library 表或读取失败: {str(e)}'}

        inserted = 0
        updated = 0
        total = len(records)

        # 合并：存在则更新，不存在则插入
        for call_sign, qth, equipment, power, antenna, access_method in records:
            if not call_sign:
                continue
            dst_cursor.execute("SELECT id FROM call_sign_library WHERE call_sign = ?", (call_sign,))
            row = dst_cursor.fetchone()
            if row:
                dst_cursor.execute('''
                    UPDATE call_sign_library
                    SET qth = ?, equipment = ?, power = ?, antenna = ?, access_method = ?
                    WHERE call_sign = ?
                ''', (qth, equipment, power, antenna, access_method, call_sign))
                updated += 1
            else:
                dst_cursor.execute('''
                    INSERT INTO call_sign_library (call_sign, qth, equipment, power, antenna, access_method)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (call_sign, qth, equipment, power, antenna, access_method))
                inserted += 1

        # 设备表仅新增：确保主库设备表存在
        dst_cursor.execute('''
        CREATE TABLE IF NOT EXISTS walkie_talkies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            model TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        walkie_talkies_new_added = 0
        try:
            src_cursor.execute("SELECT brand, model FROM walkie_talkies")
            equip_records = src_cursor.fetchall()
            for brand, model in equip_records:
                if not brand or not model:
                    continue
                # 如果主库不存在该品牌+型号，则插入新设备
                dst_cursor.execute("SELECT id FROM walkie_talkies WHERE brand = ? AND model = ?", (brand, model))
                exists = dst_cursor.fetchone()
                if not exists:
                    dst_cursor.execute("INSERT INTO walkie_talkies (brand, model) VALUES (?, ?)", (brand, model))
                    walkie_talkies_new_added += 1
        except Exception as e:
            # 上传库可能没有设备表，忽略该错误
            logging.info(f"上传数据库不包含 walkie_talkies 表或读取失败，已跳过设备合并: {str(e)}")

        dst_conn.commit()
        src_conn.close()
        dst_conn.close()

        result = {
            'success': True,
            'message': '主控数据库合并完成',
            'original_filename': original_filename,
            'backup_created': os.path.exists(backup_path) if backup_path else False,
            'stats': {
                'total_records_in_upload': total,
                'inserted': inserted,
                'updated': updated,
                'walkie_talkies_new_added': walkie_talkies_new_added
            }
        }
        logging.info(f"合并结果: {result['stats']}")
        logging.debug(f"完整返回结果: {result}")
        return result

    except Exception as e:
        logging.error(f"处理数据库文件时出错: {str(e)}", exc_info=True)
        return {
            'success': False,
            'error': f'处理上传数据库时出错: {str(e)}',
            'error_details': str(e)
        }

def sync_to_master_database(call_sign, qth, equipment, power, antenna, access_method=None):
    """将呼号信息同步到主数据库"""
    try:
        # 连接主数据库
        conn = sqlite3.connect(MASTER_DB_PATH)
        cursor = conn.cursor()
        
        # 确保主数据库表存在（包含access_method字段）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS call_sign_library (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_sign TEXT UNIQUE NOT NULL,
                qth TEXT,
                equipment TEXT,
                power TEXT,
                antenna TEXT,
                access_method TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 检查呼号是否已存在
        cursor.execute("SELECT id FROM call_sign_library WHERE call_sign = ?", (call_sign,))
        existing_record = cursor.fetchone()
        
        if existing_record:
            # 更新现有记录
            cursor.execute('''
                UPDATE call_sign_library 
                SET qth = ?, equipment = ?, power = ?, antenna = ?, access_method = ?, last_updated = CURRENT_TIMESTAMP
                WHERE call_sign = ?
            ''', (qth, equipment, power, antenna, access_method, call_sign))
            logging.info(f"已更新主数据库呼号: {call_sign}")
        else:
            # 插入新记录
            cursor.execute('''
                INSERT INTO call_sign_library (call_sign, qth, equipment, power, antenna, access_method)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (call_sign, qth, equipment, power, antenna, access_method))
            logging.info(f"已添加新呼号到主数据库: {call_sign}")
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        logging.error(f"同步呼号到主数据库失败: {str(e)}")

@app.route('/api/mobile_roll_call/sync_all_to_master', methods=['POST'])
def sync_all_mobile_records_to_master():
    """将所有手机点名记录同步到主数据库"""
    try:
        # 连接mobile数据库
        mobile_conn = sqlite3.connect(MOBILE_DB_PATH)
        mobile_cursor = mobile_conn.cursor()
        
        # 获取所有手机点名表
        mobile_cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'mobile_roll_call_records_%'")
        tables = mobile_cursor.fetchall()
        
        total_synced = 0
        errors = []
        
        # 连接主数据库
        master_conn = sqlite3.connect(MASTER_DB_PATH)
        master_cursor = master_conn.cursor()
        
        # 确保主数据库表存在
        master_cursor.execute('''
            CREATE TABLE IF NOT EXISTS call_sign_library (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                call_sign TEXT UNIQUE NOT NULL,
                qth TEXT,
                equipment TEXT,
                power TEXT,
                antenna TEXT,
                access_method TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        for table in tables:
            table_name = table[0]
            try:
                # 查询该表的所有记录
                mobile_cursor.execute(f'''
                    SELECT DISTINCT call_sign, qth, equipment, power, antenna, access_method 
                    FROM {table_name} 
                    WHERE call_sign IS NOT NULL AND call_sign != ''
                ''')
                records = mobile_cursor.fetchall()
                
                for call_sign, qth, equipment, power, antenna, access_method in records:
                    try:
                        # 检查呼号是否已存在
                        master_cursor.execute("SELECT id FROM call_sign_library WHERE call_sign = ?", (call_sign,))
                        existing_record = master_cursor.fetchone()
                        
                        if existing_record:
                            # 更新现有记录
                            master_cursor.execute('''
                                UPDATE call_sign_library 
                                SET qth = ?, equipment = ?, power = ?, antenna = ?, access_method = ?, last_updated = CURRENT_TIMESTAMP
                                WHERE call_sign = ?
                            ''', (qth, equipment, power, antenna, access_method, call_sign))
                        else:
                            # 插入新记录
                            master_cursor.execute('''
                                INSERT INTO call_sign_library (call_sign, qth, equipment, power, antenna, access_method)
                                VALUES (?, ?, ?, ?, ?, ?)
                            ''', (call_sign, qth, equipment, power, antenna, access_method))
                        
                        total_synced += 1
                        
                    except Exception as e:
                        errors.append(f"呼号 {call_sign} 同步失败: {str(e)}")
                
            except Exception as e:
                errors.append(f"表 {table_name} 处理失败: {str(e)}")
        
        master_conn.commit()
        master_conn.close()
        mobile_conn.close()
        
        result = {
            'success': True,
            'message': f'同步完成，共处理 {total_synced} 条记录',
            'total_synced': total_synced,
            'errors': errors
        }
        
        if errors:
            result['error_count'] = len(errors)
            logging.warning(f"同步过程中出现 {len(errors)} 个错误")
        
        logging.info(f"批量同步完成: {total_synced} 条记录")
        return jsonify(result)
        
    except Exception as e:
        logging.error(f"批量同步失败: {str(e)}")
        return jsonify({'error': f'批量同步失败: {str(e)}'}), 500

# ZIP文件处理函数
def process_zip_file(file_path, original_filename):
    """处理上传的ZIP文件"""
    try:
        # 解压ZIP文件
        extract_dir = os.path.join(app.config['UPLOAD_FOLDER'], f"extract_{dt.now().strftime('%Y%m%d_%H%M%S')}")
        os.makedirs(extract_dir, exist_ok=True)
        
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # 查找数据库文件
        db_files = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                if file.endswith('.db'):
                    db_files.append(os.path.join(root, file))
        
        if not db_files:
            return {'error': 'ZIP文件中没有找到数据库文件'}
        
        # 处理找到的数据库文件
        results = []
        for db_file in db_files:
            result = process_database_file(db_file, os.path.basename(db_file))
            results.append(result)
        
        # 清理临时解压目录
        shutil.rmtree(extract_dir)
        
        return {
            'success': True,
            'message': f'ZIP文件处理完成，找到 {len(db_files)} 个数据库文件',
            'results': results
        }
        
    except Exception as e:
        logging.error(f"处理ZIP文件时出错: {str(e)}")
        raise e

# 启动服务器
if __name__ == '__main__':
    logging.info(f"启动上传服务器 v{VERSION}")
    logging.info(f"服务器地址: http://{SERVER_HOST}:{SERVER_PORT}")
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=DEBUG_MODE)