#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试 BH2VLF NET 4+ 记录问题
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))

from tools.pi_star_http_test import PiStarHttpTester
from datetime import datetime, timedelta

def debug_bh2vlf():
    """调试 BH2VLF NET 4+ 记录问题"""
    
    print("=" * 60)
    print("调试 BH2VLF NET 4+ 记录问题")
    print("=" * 60)
    
    # 创建测试器
    tester = PiStarHttpTester('192.168.220.121', timeout=10)
    
    # 连接和登录
    if not tester.test_connection():
        print("❌ 连接失败")
        return
    
    if not tester.login():
        print("❌ 登录失败")
        return
    
    print("✅ 连接和登录成功")
    
    # 获取状态信息
    status_info = tester.get_status_info()
    
    if not status_info:
        print("❌ 无法获取状态信息")
        return
    
    call_records = status_info.get('call_records', [])
    
    print(f"\n📊 解析结果统计:")
    print(f"   总记录数: {len(call_records)}")
    
    if not call_records:
        print("❌ 没有找到任何通话记录")
        
        # 尝试查看原始HTML内容
        print("\n🔍 尝试分析原始HTML内容...")
        try:
            response = tester.session.get("http://192.168.220.121/", timeout=10)
            html_content = response.text
            
            # 搜索 BH2VLF
            if 'BH2VLF' in html_content:
                print("✅ 在HTML中找到了 BH2VLF")
                
                # 提取包含 BH2VLF 的行
                lines = html_content.split('\n')
                for i, line in enumerate(lines):
                    if 'BH2VLF' in line:
                        print(f"   第{i+1}行: {line.strip()}")
                        # 显示前后几行作为上下文
                        for j in range(max(0, i-2), min(len(lines), i+3)):
                            if j != i:
                                print(f"   第{j+1}行: {lines[j].strip()}")
                        break
            else:
                print("❌ 在HTML中没有找到 BH2VLF")
                
            # 搜索 NET
            if 'NET' in html_content:
                print("✅ 在HTML中找到了 NET")
            else:
                print("❌ 在HTML中没有找到 NET")
                
        except Exception as e:
            print(f"❌ 分析HTML内容失败: {e}")
    else:
        print("\n📋 找到的通话记录:")
        for i, record in enumerate(call_records):
            print(f"   {i+1}. 呼号: {record['call_sign']}, 来源: {record['source']}, 时长: {record['duration']}秒, 时间: {record['time']}")
            
            # 检查是否符合条件
            source_ok = record['source'] == 'net'
            duration_ok = record['duration'] >= 0.5
            
            print(f"      条件检查: source='net': {source_ok}, 时长>=0.5秒: {duration_ok}")
            
            # 检查时间条件
            if record['time']:
                try:
                    current_time = datetime.now()
                    # 尝试解析时间
                    time_parts = record['time'].split(':')
                    if len(time_parts) == 3:
                        record_time = datetime(current_time.year, current_time.month, current_time.day, 
                                             int(time_parts[0]), int(time_parts[1]), int(time_parts[2]))
                    elif len(time_parts) == 2:
                        record_time = datetime(current_time.year, current_time.month, current_time.day, 
                                             0, int(time_parts[0]), int(time_parts[1]))
                    else:
                        record_time = None
                    
                    if record_time:
                        thirty_seconds_ago = current_time - timedelta(seconds=60)
                        time_ok = record_time >= thirty_seconds_ago
                        print(f"      时间条件: {record['time']} >= {thirty_seconds_ago.strftime('%H:%M:%S')}: {time_ok}")
                    else:
                        print(f"      时间条件: 无法解析时间")
                except Exception as e:
                    print(f"      时间条件: 解析失败 - {e}")
            else:
                print(f"      时间条件: 没有时间信息")
    
    print("\n" + "=" * 60)

if __name__ == '__main__':
    debug_bh2vlf()