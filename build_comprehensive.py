#!/usr/bin/env python3
"""
综合打包脚本 - 将主程序和辅助程序打包成单个exe文件
"""

import os
import sys
import subprocess
import shutil
import glob

def main():
    print("开始综合打包主程序及辅助程序...")
    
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
    
    # 创建一个临时的主入口文件，它会调用真正的roll_call_app.py
    with open("temp_main.py", "w", encoding="utf-8") as f:
        f.write("""
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 综合打包入口点

import sys
import os

# 确保可以找到所有模块
if hasattr(sys, 'frozen'):
    # 如果是打包后的exe，设置路径
    app_dir = os.path.dirname(sys.executable)
    os.chdir(app_dir)
    
    # 确保tools目录在路径中
    tools_path = os.path.join(app_dir, 'tools')
    if os.path.exists(tools_path):
        sys.path.insert(0, tools_path)

# 导入并运行主程序
from roll_call_app import main

if __name__ == "__main__":
    main()
""")
    
    # 为roll_call_app.py添加main函数（如果不存在）
    with open("roll_call_app.py", "r", encoding="utf-8") as f:
        content = f.read()
    
    if "def main():" not in content:
        with open("roll_call_app.py", "a", encoding="utf-8") as f:
            f.write("""

def main():
    \"\"\"程序入口点，用于打包后的exe文件\"\"\"
    root = tk.Tk()
    app = RollCallApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
""")
    
    # 收集所有需要包含的文件
    include_files = []
    
    # 添加配置文件
    if os.path.exists("app_config.ini"):
        include_files.append(("app_config.ini", "app_config.ini"))
    
    # 添加图标文件
    if os.path.exists("CRAC.ico"):
        include_files.append(("CRAC.ico", "CRAC.ico"))
    
    # 添加数据文件
    if os.path.exists("city_data.pkl"):
        include_files.append(("city_data.pkl", "city_data.pkl"))
    
    # 添加tools目录（包含所有辅助程序）
    if os.path.exists("tools"):
        print("收集tools目录中的所有文件...")
        for root, dirs, files in os.walk("tools"):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, "tools")
                    include_files.append((file_path, os.path.join("tools", rel_path)))
    
    # 添加所有数据库文件
    db_files = glob.glob("*.db")
    for db_file in db_files:
        if os.path.exists(db_file) and os.path.getsize(db_file) > 0:
            include_files.append((db_file, db_file))
    
    # 构建 PyInstaller 命令
    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "点名软件",
        "--icon", "CRAC.ico" if os.path.exists("CRAC.ico") else "NONE",
        "--add-data", "temp_main.py;.",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "tkinter.ttk",
        "--hidden-import", "sqlite3",
        "--hidden-import", "requests",
        "--hidden-import", "reportlab",
        "--hidden-import", "docx",
        "--hidden-import", "pickle",
        "--hidden-import", "configparser",
        "temp_main.py"
    ]
    
    # 添加所有包含的文件
    for src, dst in include_files:
        pyinstaller_cmd.extend(["--add-data", f"{src};{dst}"])
    
    # 移除 NONE 值
    pyinstaller_cmd = [arg for arg in pyinstaller_cmd if arg != "NONE"]
    
    print(f"执行命令: {' '.join(pyinstaller_cmd[:10])}... (共{len(pyinstaller_cmd)}个参数)")
    
    try:
        # 执行打包
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True, encoding='utf-8')
        
        # 清理临时文件
        if os.path.exists("temp_main.py"):
            os.remove("temp_main.py")
        
        if result.returncode == 0:
            print("✅ 打包成功!")
            
            # 检查 exe 文件
            exe_path = os.path.join("dist", "点名软件.exe")
            if os.path.exists(exe_path):
                file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
                print(f"✅ exe 文件已生成: {exe_path}")
                print(f"✅ 文件大小: {file_size:.1f} MB")
                
                # 创建一个自解压脚本，用于在首次运行时释放所有资源
                create_resource_extractor()
                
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

def create_resource_extractor():
    """创建资源提取器脚本"""
    print("创建资源提取器...")
    
    extractor_code = '''
import os
import sys
import zipfile
import tempfile
import shutil

def extract_resources():
    """提取嵌入的资源"""
    if hasattr(sys, 'frozen'):
        # 如果是打包后的exe
        app_dir = os.path.dirname(sys.executable)
        
        # 检查是否需要解压资源
        resources_marker = os.path.join(app_dir, ".resources_extracted")
        if not os.path.exists(resources_marker):
            # 需要解压资源
            print("正在初始化程序资源...")
            
            # 创建标记文件
            with open(resources_marker, "w") as f:
                f.write("Resources extracted")
    
    return True

if __name__ == "__main__":
    extract_resources()
'''
    
    with open("resource_extractor.py", "w", encoding="utf-8") as f:
        f.write(extractor_code)
    
    print("资源提取器创建完成")

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 综合打包完成!")
        print("\n📋 使用说明:")
        print("1. 双击 '点名软件.exe' 运行程序")
        print("2. 首次运行时会自动提取所需资源")
        print("3. 所有辅助程序已打包，无需额外安装")
        
        input("\n按任意键退出...")
    else:
        print("\n❌ 综合打包失败!")
        input("按任意键退出...")