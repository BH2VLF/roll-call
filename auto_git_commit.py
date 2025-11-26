#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动Git提交脚本
在代码更改后自动执行git add和git commit操作
"""

import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

class AutoGitCommit:
    def __init__(self, repo_path=None):
        self.repo_path = repo_path or Path.cwd()
        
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
            # 检查是否有未暂存或已暂存的更改
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            return len(result.stdout.strip()) > 0
        except:
            return False
    
    def get_changed_files_summary(self):
        """获取更改文件的摘要"""
        try:
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                cwd=self.repo_path,
                capture_output=True,
                text=True
            )
            
            lines = result.stdout.strip().split('\n') if result.stdout.strip() else []
            added = []
            modified = []
            deleted = []
            renamed = []
            
            for line in lines:
                if not line:
                    continue
                status = line[:2]
                file_path = line[3:]
                
                if status == '??':
                    added.append(file_path)
                elif status[0] in ['M', 'A']:
                    modified.append(file_path)
                elif status[0] == 'D':
                    deleted.append(file_path)
                elif status[0] == 'R':
                    renamed.append(file_path)
            
            return {
                'added': added,
                'modified': modified, 
                'deleted': deleted,
                'renamed': renamed
            }
        except:
            return {}
    
    def auto_commit(self, custom_message=None):
        """执行自动提交"""
        if not self.is_git_repo():
            print("❌ 当前目录不是Git仓库")
            return False
        
        if not self.has_changes():
            print("✅ 没有需要提交的更改")
            return True
        
        # 获取更改摘要
        changes = self.get_changed_files_summary()
        
        # 生成提交消息
        if custom_message:
            commit_message = custom_message
        else:
            commit_message = self.generate_commit_message(changes)
        
        print(f"🔄 正在提交更改...")
        print(f"📝 提交消息: {commit_message}")
        
        try:
            # 添加所有更改
            subprocess.run(
                ['git', 'add', '.'],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            # 提交更改
            subprocess.run(
                ['git', 'commit', '-m', commit_message],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            
            print("✅ Git提交成功!")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Git提交失败: {e}")
            return False
    
    def generate_commit_message(self, changes):
        """根据更改内容生成提交消息"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        parts = []
        
        if changes.get('added'):
            if len(changes['added']) <= 3:
                parts.append(f"新增: {', '.join(changes['added'])}")
            else:
                parts.append(f"新增: {len(changes['added'])}个文件")
        
        if changes.get('modified'):
            if len(changes['modified']) <= 3:
                parts.append(f"修改: {', '.join(changes['modified'])}")
            else:
                parts.append(f"修改: {len(changes['modified'])}个文件")
        
        if changes.get('deleted'):
            if len(changes['deleted']) <= 3:
                parts.append(f"删除: {', '.join(changes['deleted'])}")
            else:
                parts.append(f"删除: {len(changes['deleted'])}个文件")
        
        if changes.get('renamed'):
            parts.append(f"重命名: {len(changes['renamed'])}个文件")
        
        if parts:
            return f"{timestamp} - {'; '.join(parts)}"
        else:
            return f"{timestamp} - 自动提交更改"

def main():
    """命令行入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='自动Git提交工具')
    parser.add_argument('-m', '--message', help='自定义提交消息')
    parser.add_argument('-p', '--path', help='Git仓库路径')
    parser.add_argument('--check', action='store_true', help='仅检查状态，不提交')
    
    args = parser.parse_args()
    
    # 创建自动提交器
    auto_committer = AutoGitCommit(args.path)
    
    if args.check:
        # 仅检查状态
        if auto_committer.has_changes():
            print("📝 有未提交的更改:")
            changes = auto_committer.get_changed_files_summary()
            for change_type, files in changes.items():
                if files:
                    print(f"  {change_type}: {', '.join(files)}")
        else:
            print("✅ 没有未提交的更改")
        return
    
    # 执行自动提交
    success = auto_committer.auto_commit(args.message)
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()