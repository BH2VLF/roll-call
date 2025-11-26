#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试 PI-STAR 表格结构，分析 BH2VLF NET 4+ 记录
"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime

def debug_table_structure():
    """调试表格结构"""
    
    print("=" * 60)
    print("调试 PI-STAR 表格结构 - BH2VLF NET 4+")
    print("=" * 60)
    
    base_url = "http://192.168.220.121"
    username = "pi-star"
    password = "raspberry"
    
    session = requests.Session()
    session.auth = (username, password)
    
    # 检查主页
    url = base_url + "/"
    print(f"🔍 分析页面: {url}")
    
    try:
        response = session.get(url, timeout=10)
        
        if response.status_code == 200:
            html_content = response.text
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 找到所有表格
            tables = soup.find_all('table')
            
            print(f"📊 找到 {len(tables)} 个表格")
            
            for table_idx, table in enumerate(tables):
                table_text = table.get_text()
                
                # 检查表格是否包含 BH2VLF
                if 'BH2VLF' in table_text:
                    print(f"\n🎯 表格 {table_idx+1} 包含 BH2VLF:")
                    
                    rows = table.find_all('tr')
                    print(f"   总行数: {len(rows)}")
                    
                    # 分析表头
                    if rows:
                        header_row = rows[0]
                        header_cells = header_row.find_all(['th', 'td'])
                        headers = [cell.get_text(strip=True) for cell in header_cells]
                        print(f"   表头: {headers}")
                        
                        # 查找包含 BH2VLF 的行
                        bh2vlf_rows = []
                        for row_idx, row in enumerate(rows[1:], 1):  # 跳过表头
                            row_text = row.get_text()
                            if 'BH2VLF' in row_text:
                                bh2vlf_rows.append((row_idx, row))
                        
                        print(f"   找到 {len(bh2vlf_rows)} 行包含 BH2VLF:")
                        
                        for row_idx, row in bh2vlf_rows:
                            cells = row.find_all(['td', 'th'])
                            cell_texts = [cell.get_text(strip=True) for cell in cells]
                            
                            print(f"\n   📋 行 {row_idx}:")
                            for i, cell_text in enumerate(cell_texts):
                                if cell_text:  # 只显示非空单元格
                                    print(f"      列 {i+1}: '{cell_text}'")
                            
                            # 分析这一行是否符合我们的条件
                            print(f"   🔍 条件分析:")
                            
                            # 查找呼号
                            call_sign = None
                            for i, cell_text in enumerate(cell_texts):
                                if 'BH2VLF' in cell_text:
                                    call_sign = cell_text.replace('(GPS)', '').replace('(gps)', '').strip()
                                    print(f"      呼号: {call_sign} (列 {i+1})")
                                    break
                            
                            # 查找来源 (NET)
                            source = None
                            for i, cell_text in enumerate(cell_texts):
                                if 'NET' in cell_text.upper():
                                    source = 'net'
                                    print(f"      来源: {source} (列 {i+1}: '{cell_text}')")
                                    break
                            
                            # 查找时长
                            duration = None
                            duration_text = None
                            for i, cell_text in enumerate(cell_texts):
                                # 查找包含数字和秒的文本
                                duration_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:sec|seconds|秒|s)?', cell_text.lower())
                                if duration_match:
                                    duration = float(duration_match.group(1))
                                    duration_text = cell_text
                                    print(f"      时长: {duration}秒 (列 {i+1}: '{duration_text}')")
                                    
                                    # 检查时长条件
                                    duration_ok = duration >= 0.5
                                    print(f"      时长条件 (>=0.5秒): {duration_ok}")
                                    break
                            
                            # 查找时间
                            time_text = None
                            for i, cell_text in enumerate(cell_texts):
                                time_match = re.search(r'\d{1,2}:\d{2}(?::\d{2})?', cell_text)
                                if time_match:
                                    time_text = cell_text
                                    print(f"      时间: {time_text} (列 {i+1})")
                                    
                                    # 检查时间条件
                                    try:
                                        current_time = datetime.now()
                                        time_parts = time_text.split(':')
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
                                            print(f"      时间条件 (60秒内): {time_ok}")
                                            print(f"      记录时间: {record_time.strftime('%H:%M:%S')}")
                                            print(f"      阈值时间: {thirty_seconds_ago.strftime('%H:%M:%S')}")
                                    except Exception as e:
                                        print(f"      时间解析失败: {e}")
                                    break
                            
                            # 总结
                            print(f"   📝 总结:")
                            print(f"      呼号: {call_sign}")
                            print(f"      来源: {source}")
                            print(f"      时长: {duration}秒")
                            print(f"      时间: {time_text}")
                            
                            # 判断是否符合所有条件
                            all_conditions = (
                                call_sign is not None,
                                source == 'net',
                                duration is not None and duration >= 0.5,
                                time_text is not None  # 时间条件暂时忽略，因为可能已经过期
                            )
                            
                            print(f"      符合条件: {all_conditions}")
                            print(f"      最终结果: {'✅ 符合要求' if all(all_conditions) else '❌ 不符合要求'}")
                            
                            if not all(all_conditions):
                                failed_conditions = []
                                condition_names = ["呼号存在", "来源为NET", "时长>=0.5秒", "时间存在"]
                                for i, condition in enumerate(all_conditions):
                                    if not condition:
                                        failed_conditions.append(condition_names[i])
                                print(f"      失败条件: {', '.join(failed_conditions)}")
                    
                    print(f"\n" + "-" * 60)
        
        else:
            print(f"❌ 访问失败 (状态码: {response.status_code})")
            
    except Exception as e:
        print(f"❌ 访问出错: {e}")
    
    print("=" * 60)

if __name__ == '__main__':
    debug_table_structure()