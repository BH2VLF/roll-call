#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用自动Git工具安装脚本
将universal_auto_git.py复制到指定项目并创建快捷方式
"""

import os
import sys
import shutil
from pathlib import Path

def install_to_project(project_path):
    """安装自动Git工具到指定项目"""
    project_path = Path(project_path).resolve()
    current_dir = Path(__file__).parent
    
    # 检查项目路径是否存在
    if not project_path.exists():
        print(f"❌ 项目路径不存在: {project_path}")
        return False
    
    # 检查是否为Git仓库
    git_dir = project_path / '.git'
    if not git_dir.exists():
        print(f"⚠️ {project_path} 不是Git仓库")
        response = input("是否继续安装? (y/N): ")
        if response.lower() != 'y':
            return False
    
    # 复制主脚本
    source_script = current_dir / 'universal_auto_git.py'
    target_script = project_path / 'auto_git.py'
    
    try:
        shutil.copy2(source_script, target_script)
        print(f"✅ 已复制脚本到: {target_script}")
    except Exception as e:
        print(f"❌ 复制脚本失败: {e}")
        return False
    
    # 创建Windows批处理文件
    if os.name == 'nt':  # Windows
        bat_content = '''@echo off
chcp 65001 >nul
title 自动Git工具

python auto_git.py %*
pause
'''
        bat_file = project_path / 'auto_git.bat'
        try:
            with open(bat_file, 'w', encoding='utf-8') as f:
                f.write(bat_content)
            print(f"✅ 已创建批处理文件: {bat_file}")
        except Exception as e:
            print(f"❌ 创建批处理文件失败: {e}")
    
    # 创建Linux/Mac shell脚本
    else:
        sh_content = '''#!/bin/bash
echo "自动Git工具"
python3 auto_git.py "$@"
'''
        sh_file = project_path / 'auto_git.sh'
        try:
            with open(sh_file, 'w', encoding='utf-8') as f:
                f.write(sh_content)
            os.chmod(sh_file, 0o755)  # 添加执行权限
            print(f"✅ 已创建shell脚本: {sh_file}")
        except Exception as e:
            print(f"❌ 创建shell脚本失败: {e}")
    
    # 创建README文件
    readme_content = f'''# 自动Git工具

本项目已安装通用自动Git提交工具。

## 快速开始

### 命令行使用：
```bash
# 立即提交当前更改
python auto_git.py

# 自定义提交消息
python auto_git.py -m "修复了某个bug"

# 启动文件监控
python auto_git.py --watch

# 查看帮助
python auto_git.py --help
```

### 图形化使用：
- Windows: 双击 `auto_git.bat`
- Linux/Mac: 运行 `./auto_git.sh`

## 配置

首次运行后会创建 `.auto_git_config.json` 配置文件，可以自定义：
- 监控间隔
- 忽略文件模式
- 重要文件类型
- 自动推送等

详细说明请参考: https://github.com/your-repo/auto-git-tool

安装日期: {Path().cwd()}
'''
    
    readme_file = project_path / 'AUTO_GIT_README.md'
    try:
        with open(readme_file, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"✅ 已创建说明文件: {readme_file}")
    except Exception as e:
        print(f"❌ 创建说明文件失败: {e}")
    
    return True

def main():
    print("=" * 60)
    print("通用自动Git工具安装程序")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        project_path = sys.argv[1]
    else:
        # 交互式输入
        print("\n请选择安装方式:")
        print("1. 安装到当前目录")
        print("2. 安装到指定路径")
        print("3. 安装到多个项目")
        
        choice = input("\n请选择 (1-3): ").strip()
        
        if choice == "1":
            project_path = "."
        elif choice == "2":
            project_path = input("请输入项目路径: ").strip()
        elif choice == "3":
            paths = input("请输入多个项目路径（用空格分隔）: ").strip().split()
            for path in paths:
                print(f"\n{'='*40}")
                print(f"安装到: {path}")
                print('='*40)
                install_to_project(path)
            return
        else:
            print("❌ 无效选择")
            return
    
    print(f"\n📦 安装到: {project_path}")
    success = install_to_project(project_path)
    
    if success:
        print("\n🎉 安装完成!")
        print("\n📋 下一步:")
        print(f"1. cd {project_path}")
        print("2. python auto_git.py --help")
        print("3. python auto_git.py --config  # 查看配置")
    else:
        print("\n❌ 安装失败!")

if __name__ == '__main__':
    main()