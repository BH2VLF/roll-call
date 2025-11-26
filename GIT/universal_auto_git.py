#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通用自动Git提交工具
适用于任何Python项目，无需修改即可使用
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
from datetime import datetime
import time
import json

class UniversalAutoGit:
    def __init__(self, repo_path=".", config_file=".auto_git_config.json"):
        self.repo_path = Path(repo_path).resolve()
        self.config_file = self.repo_path / config_file
        self.config = self.load_config()
        
    def load_config(self):
        """加载配置文件"""
        default_config = {
            "min_commit_interval": 60,
            "watch_interval": 30,
            "auto_push": False,
            "ignore_patterns": [
                ".git/",
                "__pycache__/",
                "*.pyc",
                "*.pyo",
                ".DS_Store",
                "Thumbs.db",
                "*.log",
                "*.tmp",
                "*.temp",
                "build/",
                "dist/",
                "*.egg-info/",
                ".pytest_cache/",
                ".coverage",
                "htmlcov/",
                ".vscode/",
                ".idea/",
                "*.swp",
                "*.swo",
                "node_modules/",
                ".env",
                "*.bak",
                "*.backup"
            ],
            "important_extensions": [
                ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".cpp", ".c", ".h",
                ".hpp", ".cs", ".php", ".rb", ".go", ".rs", ".swift", ".kt",
                ".html", ".css", ".scss", ".less", ".xml", ".json", ".yaml", ".yml",
                ".md", ".txt", ".rst", ".ini", ".cfg", ".conf", ".toml",
                ".sql", ".sh", ".bat", ".ps1", ".dockerfile", "Dockerfile",
                ".gitignore", ".gitattributes", "LICENSE", "README*", "CHANGELOG*"
            ]
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # 合并配置
                    default_config.update(user_config)
            except Exception as e:
                print(f"⚠️ 配置文件读取失败，使用默认配置: {e}")
        
        return default_config
    
    def save_config(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"❌ 配置文件保存失败: {e}")
            return False
    
    def is_git_repo(self):
        """检查是否为git仓库"""
        try:
            result = subprocess.run(
                ['git', 'rev-parse', '--git-dir'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0
        except:
            return False
    
    def has_changes(self):
        """检查是否有未提交的更改"""
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            return len(result.stdout.strip()) > 0
        except:
            return False
    
    def should_ignore_file(self, file_path):
        """判断是否应该忽略文件"""
        path_str = str(file_path)
        
        for pattern in self.config["ignore_patterns"]:
            if pattern.endswith('/'):
                # 目录模式
                if f"/{pattern}" in path_str or path_str.startswith(pattern):
                    return True
            elif '*' in pattern:
                # 通配符模式
                import fnmatch
                if fnmatch.fnmatch(file_path.name, pattern):
                    return True
            else:
                # 精确匹配
                if pattern in path_str:
                    return True
        
        return False
    
    def has_important_changes(self):
        """检查是否有重要的文件变化"""
        if not self.has_changes():
            return False
        
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                
                file_path = line[3:]
                
                # 忽略匹配的文件
                if self.should_ignore_file(Path(file_path)):
                    continue
                
                # 检查是否为重要文件
                file_ext = Path(file_path).suffix.lower()
                if (file_ext in self.config["important_extensions"] or 
                    any(pattern in file_path for pattern in ["README", "LICENSE", "CHANGELOG", "Dockerfile"])):
                    return True
                
                # 检查是否为配置文件或特殊文件
                special_files = ["package.json", "requirements.txt", "setup.py", 
                               "pyproject.toml", "Cargo.toml", "pom.xml", "build.gradle"]
                if Path(file_path).name in special_files:
                    return True
            
            return False
        except:
            return False
    
    def get_change_summary(self):
        """获取更改摘要"""
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            changes = {"added": [], "modified": [], "deleted": [], "renamed": []}
            
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                
                status = line[:2]
                file_path = line[3:]
                
                if self.should_ignore_file(Path(file_path)):
                    continue
                
                if status == '??':
                    changes["added"].append(file_path)
                elif status[0] in ['M', 'A']:
                    changes["modified"].append(file_path)
                elif status[0] == 'D':
                    changes["deleted"].append(file_path)
                elif status[0] == 'R':
                    changes["renamed"].append(file_path)
            
            return changes
        except:
            return {}
    
    def auto_commit(self, message=None):
        """执行自动提交"""
        if not self.is_git_repo():
            return False, "不是Git仓库"
        
        if not self.has_important_changes():
            return True, "没有重要的更改需要提交"
        
        try:
            # 添加所有更改
            subprocess.run(
                ['git', 'add', '.'],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            # 生成提交消息
            if not message:
                changes = self.get_change_summary()
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                message = self.generate_commit_message(changes, timestamp)
            
            # 提交更改
            subprocess.run(
                ['git', 'commit', '-m', message],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            # 自动推送（如果启用）
            if self.config.get("auto_push", False):
                self.auto_push()
            
            return True, f"提交成功: {message}"
            
        except subprocess.CalledProcessError as e:
            return False, f"提交失败: {e}"
    
    def auto_push(self):
        """自动推送到远程仓库"""
        try:
            # 检查是否有远程仓库
            result = subprocess.run(
                ['git', 'remote', 'get-url', 'origin'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                subprocess.run(
                    ['git', 'push'],
                    cwd=self.repo_path,
                    check=True,
                    capture_output=True
                )
                return True, "推送成功"
            else:
                return False, "没有配置远程仓库"
                
        except subprocess.CalledProcessError as e:
            return False, f"推送失败: {e}"
    
    def generate_commit_message(self, changes, timestamp):
        """生成提交消息"""
        parts = []
        
        for change_type, files in changes.items():
            if files:
                if len(files) <= 3:
                    parts.append(f"{change_type}: {', '.join(files[:3])}")
                else:
                    parts.append(f"{change_type}: {len(files)}个文件")
        
        if parts:
            return f"{timestamp} | {'; '.join(parts)}"
        else:
            return f"{timestamp} | 自动提交"
    
    def start_watching(self):
        """开始监控文件变化"""
        print(f"🔍 开始监控: {self.repo_path}")
        print(f"⏰ 检查间隔: {self.config['watch_interval']}秒")
        print(f"📝 最小提交间隔: {self.config['min_commit_interval']}秒")
        print("按 Ctrl+C 停止监控")
        
        last_commit_time = 0
        
        try:
            while True:
                current_time = time.time()
                
                if self.has_important_changes():
                    if current_time - last_commit_time >= self.config['min_commit_interval']:
                        success, message = self.auto_commit()
                        print(f"{'✅' if success else '❌'} {message}")
                        
                        if success:
                            last_commit_time = current_time
                
                time.sleep(self.config['watch_interval'])
                
        except KeyboardInterrupt:
            print("\n👋 文件监控已停止")

def main():
    parser = argparse.ArgumentParser(
        description='通用自动Git提交工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python universal_auto_git.py                    # 立即提交
  python universal_auto_git.py -m "修复bug"       # 自定义消息
  python universal_auto_git.py --watch           # 启动监控
  python universal_auto_git.py --config          # 编辑配置
  python universal_auto_git.py --push            # 提交并推送
        """
    )
    
    parser.add_argument('-p', '--path', default='.', help='Git仓库路径')
    parser.add_argument('-m', '--message', help='自定义提交消息')
    parser.add_argument('-c', '--config', action='store_true', help='编辑配置文件')
    parser.add_argument('--watch', action='store_true', help='启动文件监控')
    parser.add_argument('--check', action='store_true', help='仅检查状态')
    parser.add_argument('--push', action='store_true', help='提交后自动推送')
    parser.add_argument('--interval', type=int, help='监控间隔（秒）')
    parser.add_argument('--min-interval', type=int, help='最小提交间隔（秒）')
    
    args = parser.parse_args()
    
    # 创建自动提交器
    auto_git = UniversalAutoGit(args.path)
    
    # 编辑配置
    if args.config:
        print("📝 当前配置:")
        print(json.dumps(auto_git.config, indent=2, ensure_ascii=False))
        print("\n💡 编辑配置文件:", auto_git.config_file)
        return
    
    # 检查Git仓库
    if not auto_git.is_git_repo():
        print(f"❌ {args.path} 不是Git仓库")
        print("💡 运行 'git init' 初始化仓库")
        sys.exit(1)
    
    # 更新配置
    if args.interval:
        auto_git.config['watch_interval'] = args.interval
        auto_git.save_config()
        print(f"✅ 监控间隔已更新为 {args.interval} 秒")
    
    if args.min_interval:
        auto_git.config['min_commit_interval'] = args.min_interval
        auto_git.save_config()
        print(f"✅ 最小提交间隔已更新为 {args.min_interval} 秒")
    
    if args.push:
        auto_git.config['auto_push'] = True
        auto_git.save_config()
        print("✅ 已启用自动推送")
    
    # 检查状态
    if args.check:
        if auto_git.has_important_changes():
            print("📝 有重要的未提交更改:")
            changes = auto_git.get_change_summary()
            for change_type, files in changes.items():
                if files:
                    print(f"  {change_type}: {', '.join(files[:5])}")
                    if len(files) > 5:
                        print(f"    ... 还有 {len(files)-5} 个文件")
        else:
            print("✅ 没有重要的未提交更改")
        return
    
    # 启动监控
    if args.watch:
        auto_git.start_watching()
        return
    
    # 执行单次提交
    success, message = auto_git.auto_commit(args.message)
    print(f"{'✅' if success else '❌'} {message}")
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()