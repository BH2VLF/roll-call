# 服务器配置文件
# 可以修改以下参数来调整服务器设置
import os
import sys

# 获取当前文件所在目录的绝对路径
base_dir = os.path.dirname(os.path.abspath(__file__))

# 上传文件保存目录 - 修改为绝对路径以适应宝塔环境
UPLOAD_FOLDER = os.path.join(base_dir, 'uploads')

# 确保上传目录存在
if not os.path.exists(UPLOAD_FOLDER):
    try:
        os.makedirs(UPLOAD_FOLDER)
        print(f"创建上传目录: {UPLOAD_FOLDER}")
    except Exception as e:
        print(f"创建上传目录失败: {str(e)}")

# 允许的文件扩展名
ALLOWED_EXTENSIONS = {'db'}

# 最大文件大小限制 (16MB)
MAX_CONTENT_LENGTH = 16 * 1024 * 1024

# 总数据库路径 - 修改为绝对路径以适应宝塔环境
MASTER_DB_PATH = os.path.join(base_dir, 'master_call_sign_library.db')

# 服务器主机地址
# 在宝塔环境中通常设置为0.0.0.0，通过宝塔的反向代理访问
# 在Docker环境中，建议设置为0.0.0.0以允许从任何地址访问
# 可以通过环境变量覆盖默认值
SERVER_HOST = os.environ.get('SERVER_HOST', '0.0.0.0')

# 服务器端口
# 在宝塔环境中可以使用较大的端口号，避免冲突
SERVER_PORT = 4567

# 是否启用调试模式
# 生产环境请设置为 False
DEBUG_MODE = False

# 客户端连接的服务器URL前缀
# 客户端会使用这个URL加上具体的API路径来访问服务器
# 请根据实际的域名设置，包含端口号4567
API_BASE_URL = 'http://bh2vlf.cn:4567'

# 管理员密码配置
# 在生产环境中，建议从环境变量中读取：
# ADMIN_PASSWORD = os.environ.get('CALL_SIGN_SERVER_PASSWORD', 'admin123')
ADMIN_PASSWORD = 'admin123'  # 请在生产环境中修改为强密码

# 客户端版本控制配置
# 当前客户端最新版本号
LATEST_CLIENT_VERSION = "1.10"

# 更新包存放目录
UPDATE_PACKAGES_DIR = os.path.join(base_dir, 'update_packages')

# 确保更新包目录存在
if not os.path.exists(UPDATE_PACKAGES_DIR):
    try:
        os.makedirs(UPDATE_PACKAGES_DIR)
        print(f"创建更新包目录: {UPDATE_PACKAGES_DIR}")
    except Exception as e:
        print(f"创建更新包目录失败: {str(e)}")

# 更新日志信息
UPDATE_NOTES = """1.0.5版本更新说明：
1. 同步服务器版本与客户端版本
2. 优化了版本控制逻辑
3. 增强了数据库更新机制
4. 修复了已知问题并优化了性能
5. 改进了版本一致性检查
"""

# 确保Python能找到项目根目录
sys.path.append(os.path.dirname(base_dir))