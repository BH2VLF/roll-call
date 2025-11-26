#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
修复 PI-STAR HTTP 测试工具中的问题
"""

import re

def fix_pi_star_file():
    """修复 pi_star_http_test.py 文件中的问题"""
    
    file_path = r"d:\编程\源码包\点名软件\tools\pi_star_http_test.py"
    
    try:
        # 读取文件
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 修复策略1：修复正则表达式和数据类型
        content = re.sub(
            r"duration_match = re\.search\(r'\(\d\+\)', duration_text\)",
            "duration_match = re.search(r'(\\\\d+(?:\\\\.\\\\d+)?)', duration_text)",
            content
        )
        
        content = re.sub(
            r"duration = int\(duration_match\.group\(1\)\)",
            "duration = float(duration_match.group(1))",
            content
        )
        
        # 修复策略2和策略3的正则表达式
        content = re.sub(
            r"duration_match = re\.search\(r'\(\d\+\)\\\\s\*\(?:sec\|seconds\|秒\)', text\)",
            "duration_match = re.search(r'(\\\\d+(?:\\\\.\\\\d+)?)\\\\s*(?:sec|seconds|秒)', text)",
            content
        )
        
        # 修复时长阈值
        content = re.sub(
            r"if duration >= 3:",
            "if duration >= 0.5:",
            content
        )
        
        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("PI-STAR HTTP 测试工具修复完成！")
        print("主要修改：")
        print("1. 正则表达式支持小数时长")
        print("2. 时长数据类型改为 float")
        print("3. 时长阈值降低到 0.5 秒")
        
    except Exception as e:
        print(f"修复失败：{str(e)}")

if __name__ == '__main__':
    fix_pi_star_file()