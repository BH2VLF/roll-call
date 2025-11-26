#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件监控和自动提交脚本
监控文件变化并自动提交到Git
"""

import os
import time
import sys
from pathlib import Path
from datetime import datetime
from git_utils import GitUtils

class FileWatcher:
    def __init__(self, watch_path=".", interval=30):
        self.watch_path = Path(watch_path)
        self.interval = interval  # 检查间隔（秒）
        self.last_commit_time = 0
        self.min_commit_interval = 60  # 最小提交间隔（秒）
        
    def get_files_mtime(self):
        """获取所有文件的修改时间"""
        file_times = {}
        try:
            for file_path in self.watch_path.rglob("*"):
                if file_path.is_file() and not self.should_ignore_file(file_path):
                    file_times[str(file_path)] = file_path.stat().st_mtime
        except PermissionError:
            pass
        return file_times
    
    def should_ignore_file(self, file_path):
        """判断是否应该忽略文件"""
        ignore_patterns = [
            '.git',
            '__pycache__',
            '.pyc',
            '.log',
            '.tmp',
            'build/',
            'dist/',
            '*.egg-info'
        ]
        
        path_str = str(file_path)
        for pattern in ignore_patterns:
            if pattern in path_str or path_str.endswith(pattern.replace('*', '')):
                return True
        return False
    
    def has_significant_changes(self):
        """检查是否有重要的文件变化"""
        if not GitUtils.has_changes(self.watch_path):
            return False
        
        # 检查变化的文件类型
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.watch_path,
                capture_output=True,
                text=True
            )
            
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                file_path = line[3:]
                
                # 忽略临时文件和构建产物
                if self.should_ignore_file(Path(file_path)):
                    continue
                
                # 如果有重要文件变化，返回True
                if file_path.endswith(('.py', '.md', '.txt', '.ini', '.json', '.spec')):
                    return True
            
            return False
        except:
            return False
    
    def start_watching(self):
        """开始监控文件变化"""
        print(f"🔍 开始监控文件变化: {self.watch_path}")
        print(f"⏰ 检查间隔: {self.interval}秒")
        print(f"📝 最小提交间隔: {self.min_commit_interval}秒")
        print("按 Ctrl+C 停止监控")
        
        try:
            while True:
                current_time = time.time()
                
                if self.has_significant_changes():
                    # 检查是否距离上次提交足够时间
                    if current_time - self.last_commit_time >= self.min_commit_interval:
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        success, message = GitUtils.auto_commit(f"自动提交文件更改 - {timestamp}")
                        
                        if success:
                            print(f"✅ {message}")
                            self.last_commit_time = current_time
                        else:
                            print(f"❌ {message}")
                
                time.sleep(self.interval)
                
        except KeyboardInterrupt:
            print("\n👋 文件监控已停止")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='文件监控和自动提交工具')
    parser.add_argument('-p', '--path', default='.', help='监控路径')
    parser.add_argument('-i', '--interval', type=int, default=30, help='检查间隔（秒）')
    parser.add_argument('--commit-once', action='store_true', help='仅提交一次，不进行监控')
    
    args = parser.parse_args()
    
    if not GitUtils.is_git_repo(args.path):
        print(f"❌ {args.path} 不是Git仓库")
        sys.exit(1)
    
    watcher = FileWatcher(args.path, args.interval)
    
    if args.commit_once:
        if watcher.has_significant_changes():
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            success, message = GitUtils.auto_commit(f"手动提交 - {timestamp}")
            print(f"{'✅' if success else '❌'} {message}")
        else:
            print("✅ 没有需要提交的更改")
    else:
        watcher.start_watching()

if __name__ == '__main__':
    main()