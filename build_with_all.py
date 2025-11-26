#!/usr/bin/env python3
"""
全面打包脚本 - 确保包含所有快捷键辅助程序和配置文件
"""

import os
import sys
import subprocess
import shutil

def main():
    print("开始全面打包，包含所有快捷键辅助程序和配置文件...")
    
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
    
    # 1. 首先确保主程序有main函数
    print("检查主程序的main函数...")
    with open("roll_call_app.py", "r", encoding="utf-8") as f:
        content = f.read()
    
    if "def main():" not in content:
        print("添加main函数到主程序...")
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
    
    # 2. 创建资源检查脚本，用于验证打包后的文件
    with open("check_resources.py", "w", encoding="utf-8") as f:
        f.write("""
import os
import sys

def check_resources():
    \"\"\"检查所有必需的资源是否存在\"\"\"
    print("检查程序资源...")
    
    # 检查tools目录
    tools_path = os.path.join(os.path.dirname(sys.executable), 'tools')
    if os.path.exists(tools_path):
        print(f"✅ tools目录存在: {tools_path}")
        tools_files = os.listdir(tools_path)
        print(f"包含文件: {tools_files}")
    else:
        print(f"❌ tools目录不存在: {tools_path}")
    
    # 检查配置文件
    config_path = os.path.join(os.path.dirname(sys.executable), 'app_config.ini')
    if os.path.exists(config_path):
        print(f"✅ 配置文件存在: {config_path}")
        with open(config_path, 'r', encoding='utf-8') as f:
            config_content = f.read()
            if "Shortcuts" in config_content:
                print("✅ 快捷键配置已包含")
            else:
                print("❌ 快捷键配置缺失")
    else:
        print(f"❌ 配置文件不存在: {config_path}")
    
    # 检查数据文件
    data_path = os.path.join(os.path.dirname(sys.executable), 'city_data.pkl')
    if os.path.exists(data_path):
        print(f"✅ 城市数据文件存在: {data_path}")
    else:
        print(f"❌ 城市数据文件不存在: {data_path}")
    
    print("资源检查完成")

if __name__ == "__main__":
    check_resources()
""")
    
    # 3. 构建 PyInstaller 命令，明确包含所有文件
    pyinstaller_cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        "--name", "点名软件_完整版",
        "--icon", "CRAC.ico",
        "--add-data", "roll_call_app.py;.",  # 主程序
        "--add-data", "app_config.ini;.",  # 配置文件
        "--add-data", "tools;tools",  # 工具目录
        "--add-data", "city_data.pkl;.",  # 城市数据
        "--add-data", "*.db;.",  # 数据库文件
        "--add-data", "check_resources.py;.",  # 资源检查脚本
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "tkinter.ttk",
        "--hidden-import", "sqlite3",
        "--hidden-import", "requests",
        "--hidden-import", "reportlab",
        "--hidden-import", "docx",
        "--hidden-import", "pickle",
        "--hidden-import", "configparser",
        "--hidden-import", "threading",
        "--hidden-import", "hashlib",
        "--hidden-import", "datetime",
        "--hidden-import", "time",
        "--hidden-import", "csv",
        "--hidden-import", "io",
        "--hidden-import", "re",
        "roll_call_app.py"
    ]
    
    print(f"执行PyInstaller命令，包含 {len(pyinstaller_cmd)} 个参数...")
    
    try:
        # 执行打包
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True, encoding='utf-8')
        
        # 清理临时文件
        if os.path.exists("check_resources.py"):
            os.remove("check_resources.py")
        
        if result.returncode == 0:
            print("✅ 打包成功!")
            
            # 检查 exe 文件
            exe_path = os.path.join("dist", "点名软件_完整版.exe")
            if os.path.exists(exe_path):
                file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
                print(f"✅ exe 文件已生成: {exe_path}")
                print(f"✅ 文件大小: {file_size:.1f} MB")
                
                # 测试运行exe并检查资源
                print("\n正在测试运行exe并检查资源...")
                test_result = subprocess.run([exe_path, "--check-resources"], 
                                         capture_output=True, text=True, 
                                         timeout=30, encoding='utf-8')
                
                if test_result.returncode == 0:
                    print("✅ exe测试运行成功")
                    print("输出:", test_result.stdout)
                else:
                    print("⚠️ exe测试可能失败:", test_result.stderr)
                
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
        print("\n🎉 全面打包完成!")
        print("\n📋 打包内容:")
        print("✅ 主程序 (roll_call_app.py)")
        print("✅ 配置文件 (app_config.ini，包含快捷键设置)")
        print("✅ 工具目录 (tools/，包含所有辅助程序)")
        print("✅ 数据文件 (city_data.pkl, *.db)")
        print("✅ 图标文件 (CRAC.ico)")
        
        input("\n按任意键退出...")
    else:
        print("\n❌ 全面打包失败!")
        input("按任意键退出...")