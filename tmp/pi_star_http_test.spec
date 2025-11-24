# -*- mode: python ; coding: utf-8 -*-

import os

block_cipher = None

# 定义数据文件
added_files = [
    ('CRAC.ico', '.'),
]

# 检查是否存在相关配置文件，如果存在则添加
if os.path.exists('app_config.ini'):
    added_files.append(('app_config.ini', '.'))

# 隐藏控制台窗口的选项
console = False

# 在开发或调试模式下，可以设置为True以显示控制台窗口
# console = True

# 设置UPX压缩
upx = False

# 定义Analysis对象
a = Analysis(
    ['pi_star_http_test.py'],
    pathex=[],
    binaries=[],
    datas=added_files,
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.scrolledtext',
        'requests',
        'bs4',
        'datetime',
        're',
        'logging',
        'io',
        'threading',
        'os'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 定义PYZ对象
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 定义EXE对象（单文件模式）
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='PI-STAR HTTP连接测试工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=upx,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=console,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='CRAC.ico',  # 设置应用程序图标
)