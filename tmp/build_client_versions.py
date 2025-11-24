#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
点名系统客户端多版本构建脚本
生成两个版本的EXE文件：
1. 带日志版本（console=True）- 用于调试
2. 不带日志版本（console=False）- 用于生产环境
两个版本都包含单文件带图标
"""

import os
import sys
import subprocess
import shutil
from datetime import datetime

def run_pyinstaller(spec_file, description):
    """运行PyInstaller构建"""
    print(f"开始构建 {description}...")
    
    try:
        # 使用Python模块方式运行PyInstaller
        result = subprocess.run([
            'python', '-m', 'PyInstaller', spec_file, '--clean'
        ], capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print(f"✓ {description} 构建成功")
            return True
        else:
            print(f"✗ {description} 构建失败")
            print(f"错误信息: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ {description} 构建异常: {str(e)}")
        return False

def create_spec_files():
    """创建两个版本的spec文件"""
    
    # 带日志版本（console=True）
    console_spec_content = '''# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['roll_call_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('call_sign_history.db', '.'),
        ('master_call_sign_library.db', '.'),
        ('app_config.ini', '.'),
        ('city_data.pkl', '.'),
        ('tools', 'tools')
    ],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder'],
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
    name='roll_call_app_with_logs',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 带控制台日志
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
    onefile=True,
)
'''

    # 不带日志版本（console=False）
    noconsole_spec_content = '''# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['roll_call_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('call_sign_history.db', '.'),
        ('master_call_sign_library.db', '.'),
        ('app_config.ini', '.'),
        ('city_data.pkl', '.'),
        ('tools', 'tools')
    ],
    hiddenimports=['PIL', 'PIL._imagingtk', 'PIL._tkinter_finder'],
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
    name='roll_call_app_no_logs',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不带控制台日志
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['CRAC.ico'],
    onefile=True,
)
'''

    # 写入spec文件
    with open('roll_call_app_with_logs.spec', 'w', encoding='utf-8') as f:
        f.write(console_spec_content)
    
    with open('roll_call_app_no_logs.spec', 'w', encoding='utf-8') as f:
        f.write(noconsole_spec_content)
    
    print("✓ Spec文件创建完成")
    return True

def cleanup_old_builds():
    """清理旧的构建文件"""
    if os.path.exists('build'):
        shutil.rmtree('build')
        print("✓ 清理旧的build目录")
    
    if os.path.exists('dist'):
        shutil.rmtree('dist')
        print("✓ 清理旧的dist目录")

def organize_output_files():
    """整理输出文件"""
    version = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = f'client_versions_{version}'
    os.makedirs(output_dir, exist_ok=True)
    
    # 复制生成的EXE文件
    exe_files = [
        ('dist/roll_call_app_with_logs.exe', f'{output_dir}/点名系统_带日志版_{version}.exe'),
        ('dist/roll_call_app_no_logs.exe', f'{output_dir}/点名系统_无日志版_{version}.exe')
    ]
    
    for src, dst in exe_files:
        if os.path.exists(src):
            shutil.copy2(src, dst)
            print(f"✓ 复制文件: {os.path.basename(dst)}")
    
    # 创建版本说明文件
    readme_content = f"""点名系统客户端版本说明
生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
版本号: {version}

包含两个版本:
1. 点名系统_带日志版_{version}.exe
   - 包含控制台窗口，显示运行日志
   - 适合调试和问题排查
   - 单文件带图标

2. 点名系统_无日志版_{version}.exe
   - 无控制台窗口，静默运行
   - 适合生产环境使用
   - 单文件带图标

两个版本功能完全相同，只是日志显示方式不同。
"""
    
    with open(f'{output_dir}/版本说明.txt', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"✓ 输出文件整理完成: {output_dir}")
    return output_dir

def main():
    """主函数"""
    print("=" * 60)
    print("点名系统客户端多版本构建脚本")
    print("=" * 60)
    
    # 检查必要文件
    required_files = ['roll_call_app.py', 'CRAC.ico', 'app_config.ini', 
                     'master_call_sign_library.db', 'call_sign_history.db', 'city_data.pkl']
    
    for file in required_files:
        if not os.path.exists(file):
            print(f"✗ 缺少必要文件: {file}")
            return False
    
    print("✓ 所有必要文件检查通过")
    
    # 清理旧构建
    cleanup_old_builds()
    
    # 创建spec文件
    if not create_spec_files():
        return False
    
    # 构建带日志版本
    if not run_pyinstaller('roll_call_app_with_logs.spec', '带日志版本'):
        return False
    
    # 构建不带日志版本
    if not run_pyinstaller('roll_call_app_no_logs.spec', '不带日志版本'):
        return False
    
    # 整理输出文件
    output_dir = organize_output_files()
    
    print("\\n" + "=" * 60)
    print("构建完成!")
    print(f"输出目录: {output_dir}")
    print("包含两个版本:")
    print("  1. 带日志版本 - 用于调试")
    print("  2. 不带日志版本 - 用于生产")
    print("=" * 60)
    
    # 清理临时spec文件
    if os.path.exists('roll_call_app_with_logs.spec'):
        os.remove('roll_call_app_with_logs.spec')
    if os.path.exists('roll_call_app_no_logs.spec'):
        os.remove('roll_call_app_no_logs.spec')
    
    print("✓ 临时文件清理完成")
    
    return True

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)