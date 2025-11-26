#!/usr/bin/env python3
"""
使用 cx_Freeze 生成 exe 文件的配置
"""

from cx_Freeze import setup, Executable
import sys

# 基础依赖
base = None
if sys.platform == "win32":
    base = "Win32GUI"  # 隐藏控制台窗口

# 构建选项
build_exe_options = {
    "packages": ["tkinter", "sqlite3", "requests", "reportlab", "PIL", "docx", "pickle", "configparser"],
    "excludes": ["matplotlib", "numpy", "pandas"],  # 排除不必要的大库
    "include_files": [
        ("app_config.ini", "app_config.ini"),
        ("tools/", "tools/"),
        ("CRAC.ico", "CRAC.ico"),
        ("city_data.pkl", "city_data.pkl"),
    ],
    "zip_include_packages": ["*"],
    "zip_exclude_packages": [],
}

setup(
    name="点名软件",
    version="1.11",
    description="业余无线电台网点名软件",
    options={"build_exe": build_exe_options},
    executables=[
        Executable(
            "roll_call_app.py",
            base=base,
            target_name="点名软件.exe",
            icon="CRAC.ico"
        )
    ]
)