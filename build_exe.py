#!/usr/bin/env python3
"""
用于生成 exe 文件的打包脚本
"""

import os
import sys
import subprocess
import shutil

def main():
    print("开始生成 exe 文件...")
    
    # 确保在正确的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # 检查主文件是否存在
    if not os.path.exists("roll_call_app.py"):
        print("错误: 找不到 roll_call_app.py 文件")
        return False
    
    # 清理之前的构建
    if os.path.exists("dist"):
        shutil.rmtree("dist")
        print("清理旧的 dist 目录")
    
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("清理旧的 build 目录")
    
    # 构建 PyInstaller 命令
    pyinstaller_cmd = [
        "C:/Users/Administrator/AppData/Local/Programs/Python/Python313/Scripts/pyinstaller.exe",
        "--onefile",
        "--windowed",
        "--name", "点名软件",
        "--icon", "CRAC.ico" if os.path.exists("CRAC.ico") else None,
        "--add-data", "app_config.ini;.",
        "--add-data", "tools;tools",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "tkinter.ttk",
        "roll_call_app.py"
    ]
    
    # 移除 None 值
    pyinstaller_cmd = [arg for arg in pyinstaller_cmd if arg is not None]
    
    print(f"执行命令: {' '.join(pyinstaller_cmd)}")
    
    try:
        # 执行打包
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ 打包成功!")
            
            # 检查 exe 文件
            exe_path = os.path.join("dist", "点名软件.exe")
            if os.path.exists(exe_path):
                file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
                print(f"✅ exe 文件已生成: {exe_path}")
                print(f"✅ 文件大小: {file_size:.1f} MB")
                return True
            else:
                print("❌ exe 文件未找到")
                return False
        else:
            print("❌ 打包失败:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ 打包过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 exe 文件生成完成!")
        input("按任意键退出...")
    else:
        print("\n❌ exe 文件生成失败!")
        input("按任意键退出...")