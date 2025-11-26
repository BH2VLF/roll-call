#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试时间条件筛选
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import re

def debug_time_condition():
    """调试时间条件"""
    
    print("=" * 60)
    print("调试时间条件筛选")
    print("=" * 60)
    
    base_url = "http://192.168.220.121"
    username = "pi-star"
    password = "raspberry"
    
    session = requests.Session()
    session.auth = (username, password)
    
    url = base_url + "/"
    
    try:
        response = session.get(url, timeout=10)
        
        if response.status_code == 200:
            html_content = response.text
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 找到包含 BH2VLF 的表格
            tables = soup.find_all('table')
            
            for table_idx, table in enumerate(tables):
                table_text = table.get_text()
                
                if 'BH2VLF' in table_text:
                    print(f"🎯 表格 {table_idx+1} 包含 BH2VLF")
                    
                    rows = table.find_all('tr')
                    
                    if rows:
                        # 获取表头
                        header_row = rows[0]
                        header_cells = header_row.find_all(['th', 'td'])
                        headers = [cell.get_text(strip=True) for cell in header_cells]
                        
                        # 查找字段索引
                        call_sign_index = None
                        source_index = None
                        duration_index = None
                        time_index = None
                        
                        for i, header in enumerate(headers):
                            header_lower = header.lower()
                            if 'callsign' in header_lower or '呼号' in header_lower:
                                call_sign_index = i
                            if 'source' in header_lower or '源' in header_lower:
                                source_index = i
                            if 'duration' in header_lower or 'sec' in header_lower or '时长' in header_lower:
                                duration_index = i
                            if 'time' in header_lower or '时间' in header_lower:
                                time_index = i
                        
                        print(f"\n📍 字段索引:")
                        print(f"   call_sign_index: {call_sign_index}")
                        print(f"   source_index: {source_index}")
                        print(f"   duration_index: {duration_index}")
                        print(f"   time_index: {time_index}")
                        
                        # 查找 BH2VLF 行并测试完整筛选条件
                        for row_idx, row in enumerate(rows[1:], 1):  # 跳过表头
                            row_text = row.get_text()
                            if 'BH2VLF' in row_text:
                                cells = row.find_all(['td', 'th'])
                                
                                print(f"\n📄 第 {row_idx} 行 BH2VLF 完整筛选测试:")
                                
                                # 提取数据
                                call_sign = cells[call_sign_index].get_text(strip=True) if call_sign_index < len(cells) else ''
                                source = cells[source_index].get_text(strip=True).lower() if source_index < len(cells) else ''
                                duration_text = cells[duration_index].get_text(strip=True) if duration_index < len(cells) else ''
                                time_text = cells[time_index].get_text(strip=True) if time_index < len(cells) else ''
                                
                                print(f"   📞 呼号: '{call_sign}'")
                                print(f"   🌐 来源: '{source}'")
                                print(f"   ⏱️  时长文本: '{duration_text}'")
                                print(f"   🕐 时间文本: '{time_text}'")
                                
                                # 条件1: 呼号存在
                                condition1 = bool(call_sign)
                                print(f"\n🧪 条件测试:")
                                print(f"   1️⃣ 呼号存在: {condition1} ✅")
                                
                                # 条件2: 来源为net
                                condition2 = source == 'net'
                                print(f"   2️⃣ 来源为'net': {condition2} ({'✅' if condition2 else '❌'})")
                                
                                # 条件3: 时长>=0.5秒
                                duration = None
                                condition3 = False
                                try:
                                    duration_match = re.search(r'(\d+(?:\.\d+)?)', duration_text)
                                    if duration_match:
                                        duration = float(duration_match.group(1))
                                        condition3 = duration >= 0.5
                                except:
                                    pass
                                print(f"   3️⃣ 时长>=0.5秒: {condition3} ({duration}秒) {'✅' if condition3 else '❌'}")
                                
                                # 条件4: 时间在60秒内
                                record_time = None
                                condition4 = False
                                try:
                                    current_time = datetime.now()
                                    print(f"   当前时间: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
                                    
                                    # 解析时间 "10:41:28 Nov 26th"
                                    time_match = re.search(r'(\d{1,2}):(\d{2}):(\d{2})\s+(\w+)\s+(\d{1,2})(?:st|nd|rd|th)?', time_text)
                                    if time_match:
                                        hour, minute, second, month_name, day = time_match.groups()
                                        
                                        # 月份映射
                                        month_map = {
                                            'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                                            'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12
                                        }
                                        
                                        month = month_map.get(month_name, current_time.month)
                                        day = int(day)
                                        
                                        # 构建记录时间
                                        record_time = datetime(current_time.year, month, day, int(hour), int(minute), int(second))
                                        print(f"   解析时间: {record_time.strftime('%Y-%m-%d %H:%M:%S')}")
                                        
                                        # 检查是否在60秒内
                                        thirty_seconds_ago = current_time - timedelta(seconds=60)
                                        print(f"   阈值时间: {thirty_seconds_ago.strftime('%Y-%m-%d %H:%M:%S')}")
                                        
                                        condition4 = record_time >= thirty_seconds_ago
                                        time_diff = (current_time - record_time).total_seconds()
                                        print(f"   时间差: {time_diff:.1f}秒")
                                        
                                except Exception as e:
                                    print(f"   时间解析失败: {e}")
                                
                                print(f"   4️⃣ 时间在60秒内: {condition4} {'✅' if condition4 else '❌'}")
                                
                                # 总体结果
                                all_conditions = [condition1, condition2, condition3, condition4]
                                all_passed = all(all_conditions)
                                print(f"\n🏁 最终结果:")
                                print(f"   所有条件通过: {all_passed} {'✅ 符合要求' if all_passed else '❌ 不符合要求'}")
                                
                                if not all_passed:
                                    failed_conditions = []
                                    condition_names = ["呼号存在", "来源为NET", "时长>=0.5秒", "时间在60秒内"]
                                    for i, condition in enumerate(all_conditions):
                                        if not condition:
                                            failed_conditions.append(condition_names[i])
                                    print(f"   失败条件: {', '.join(failed_conditions)}")
                                
                                break
                    
                    break
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
    
    print("=" * 60)

if __name__ == '__main__':
    debug_time_condition()