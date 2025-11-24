#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本 - 将点名软件打包成exe可执行文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

def check_pyinstaller():
    """检查是否安装了PyInstaller"""
    try:
        import PyInstaller
        print("✓ PyInstaller已安装")
        return True
    except ImportError:
        print("✗ PyInstaller未安装，正在安装...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✓ PyInstaller安装成功")
            return True
        except subprocess.CalledProcessError:
            print("✗ PyInstaller安装失败")
            return False

def create_spec_file():
    """创建PyInstaller spec文件"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

import sys
from pathlib import Path

# 添加当前目录到路径
sys.path.append(str(Path.cwd()))

block_cipher = None

a = Analysis(
    ['roll_call_app.py'],
    pathex=[str(Path.cwd())],
    binaries=[],
    datas=[
        ('app_config.ini', '.'),
        ('download', 'download'),
        ('server/static', 'server/static'),
        ('server/uploads', 'server/uploads'),
        ('server/update_packages', 'server/update_packages')
    ],
    hiddenimports=[
        'tkinter',
        'sqlite3',
        'requests',
        'PIL',
        'docx',
        'reportlab',
        'openpyxl',
        'xlrd',
        'xlwt'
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

# 添加必要的DLL文件
if sys.platform == 'win32':
    a.binaries += [
        ('tcl86t.dll', 'C:\\\\Windows\\\\System32\\\\tcl86t.dll', 'BINARY'),
        ('tk86t.dll', 'C:\\\\Windows\\\\System32\\\\tk86t.dll', 'BINARY'),
    ]

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='roll_call_app',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 设置为True可显示控制台窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='CRAC.ico'  # 使用存在的图标文件
)
'''

    with open('roll_call_app.spec', 'w', encoding='utf-8') as f:
        f.write(spec_content)
    print("✓ Spec文件创建成功")

def build_exe():
    """使用PyInstaller打包exe"""
    print("开始打包exe文件...")
    
    # 使用spec文件打包
    result = subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "roll_call_app.spec",
        "--noconfirm",
        "--clean"
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✓ EXE打包成功")
        return True
    else:
        print("✗ EXE打包失败")
        print("错误信息:", result.stderr)
        return False

def copy_additional_files():
    """复制额外的文件到dist目录"""
    dist_dir = Path("dist") / "roll_call_app"
    
    # 确保dist目录存在
    dist_dir.mkdir(parents=True, exist_ok=True)
    
    # 需要复制的文件列表
    files_to_copy = [
        "app_config.ini",
        "call_sign_history.db"  # 如果存在的话
    ]
    
    # 需要复制的目录
    dirs_to_copy = [
        "download",
        "server/static",
        "server/uploads",
        "server/update_packages"
    ]
    
    for file in files_to_copy:
        if Path(file).exists():
            shutil.copy2(file, dist_dir / file)
            print(f"✓ 复制文件: {file}")
    
    for dir_path in dirs_to_copy:
        if Path(dir_path).exists():
            dest_dir = dist_dir / dir_path
            if dest_dir.exists():
                shutil.rmtree(dest_dir)
            shutil.copytree(dir_path, dest_dir)
            print(f"✓ 复制目录: {dir_path}")

def create_installer_script():
    """创建安装脚本"""
    installer_content = '''@echo off
chcp 65001 >nul
echo 点名软件安装程序
echo ==================

set "INSTALL_DIR=%USERPROFILE%\\Desktop\\点名软件"

echo 正在创建安装目录...
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo 正在复制文件...
xcopy "dist\\roll_call_app\\*" "%INSTALL_DIR%\\" /E /Y /I

echo 创建桌面快捷方式...
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\点名软件.lnk'); $Shortcut.TargetPath = '%INSTALL_DIR%\\roll_call_app.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Save()"

echo.
echo 安装完成！
echo 软件已安装到: %INSTALL_DIR%
echo 桌面快捷方式已创建
echo.
pause
'''

    with open('install.bat', 'w', encoding='utf-8') as f:
        f.write(installer_content)
    print("✓ 安装脚本创建成功")

def main():
    """主函数"""
    print("点名软件打包程序")
    print("=" * 50)
    
    # 检查PyInstaller
    if not check_pyinstaller():
        print("请手动安装PyInstaller: pip install pyinstaller")
        return
    
    # 创建spec文件
    create_spec_file()
    
    # 打包exe
    if build_exe():
        # 复制额外文件
        copy_additional_files()
        
        # 创建安装脚本
        create_installer_script()
        
        print("\\n" + "=" * 50)
        print("打包完成！")
        print("生成的文件:")
        print("  - dist/roll_call_app/roll_call_app.exe (主程序)")
        print("  - install.bat (安装脚本)")
        print("\\n运行 install.bat 即可安装软件")
    else:
        print("打包失败，请检查错误信息")

if __name__ == "__main__":
    main()