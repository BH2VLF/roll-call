#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试时长解析修复
"""

import re

def test_duration_parsing():
    """测试时长解析功能"""
    
    # 新的正则表达式，支持小数
    new_pattern = r'(\d+(?:\.\d+)?)'
    
    # 测试用例
    test_cases = [
        "0.5s",     # 小数时长
        "2.5s",     # 小数时长
        "1s",       # 整数时长
        "10s",      # 整数时长
        "0.2",      # 纯小数
        "3",        # 纯整数
        "1.0sec",   # 带单位的小数
        "5seconds", # 带单位的整数
    ]
    
    print("测试新的时长解析正则表达式:")
    print("=" * 50)
    
    for test_case in test_cases:
        match = re.search(new_pattern, test_case)
        if match:
            duration = float(match.group(1))
            # 测试0.5秒阈值
            meets_threshold = duration >= 0.5
            print(f"'{test_case}' -> {duration}秒 (>=0.5秒: {meets_threshold})")
        else:
            print(f"'{test_case}' -> 解析失败")
    
    print("\n对比旧的整数正则表达式:")
    print("=" * 50)
    
    old_pattern = r'(\d+)'
    
    for test_case in test_cases:
        match = re.search(old_pattern, test_case)
        if match:
            duration = int(match.group(1))
            meets_threshold = duration >= 0.5
            print(f"'{test_case}' -> {duration}秒 (>=0.5秒: {meets_threshold})")
        else:
            print(f"'{test_case}' -> 解析失败")

if __name__ == '__main__':
    test_duration_parsing()