# -*- mode: python ; coding: utf-8 -*-

# 添加主程序所在目录到pathex
import os
import sys
# 使用os.getcwd()代替__file__
current_dir = os.getcwd()

# 添加当前目录到Python路径
sys.path.append(current_dir)

a = Analysis(
    ['roll_call_app.py'],
    pathex=[current_dir],
    binaries=[],
    datas=[
        ('app_config.ini', '.'),
        ('tools', 'tools'),
        ('city_data.pkl', '.'),
        ('call_sign_history.db', '.'),
        ('master_call_sign_library.db', '.'),
        ('master_call_sign_librar1y.db', '.'),
        ('call_sign_province_mapper.py', '.'),
        ('CRAC.ico', '.'),
        ('*.db', '.'),  # 包含所有数据库文件
        ('requirements.txt', '.'),
        ('database_version.txt', '.'),
        ('build_complete.bat', '.'),
        ('build_exe.py', '.'),
        ('build_with_all.py', '.')
    ],
    hiddenimports=[
        'PIL._tkinter_finder',
        'tkinter.ttk', 
        'sqlite3', 
        'requests', 
        'reportlab', 
        'docx', 
        'pickle', 
        'configparser', 
        'threading', 
        'hashlib', 
        'datetime', 
        'time', 
        'csv', 
        'io',
        'tools.pi_star_http_test',
        'tools.wpsd_call_sign_reader',
        'tools.quick_password_update',
        'tools.update_api_passwords',
        're',
        'os',
        'sys'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='点名软件_完整版',
    debug=False,
    bootloader_ignore_signals=True,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
)
