#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试数据提取过程
"""

import requests
from bs4 import BeautifulSoup

def debug_data_extraction():
    """调试数据提取"""
    
    print("=" * 60)
    print("调试数据提取过程")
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
                        
                        # 查找 BH2VLF 行并测试数据提取
                        for row_idx, row in enumerate(rows[1:], 1):  # 跳过表头
                            row_text = row.get_text()
                            if 'BH2VLF' in row_text:
                                cells = row.find_all(['td', 'th'])
                                
                                print(f"\n📄 第 {row_idx} 行 BH2VLF 数据提取:")
                                print(f"   总单元格数: {len(cells)}")
                                
                                # 测试每个字段的提取
                                if source_index is not None and source_index < len(cells):
                                    source_cell = cells[source_index]
                                    source_raw = source_cell.get_text()
                                    source_clean = source_raw.strip()
                                    source_lower = source_clean.lower()
                                    
                                    print(f"\n🔍 Source 字段详细分析:")
                                    print(f"   索引: {source_index}")
                                    print(f"   原始文本: '{source_raw}'")
                                    print(f"   去空格: '{source_clean}'")
                                    print(f"   转小写: '{source_lower}'")
                                    print(f"   是否包含 'net': {'net' in source_lower}")
                                    print(f"   是否等于 'net': {source_lower == 'net'}")
                                    print(f"   长度: {len(source_clean)}")
                                    
                                    # 检查是否有隐藏字符
                                    print(f"   字符编码: {[ord(c) for c in source_clean]}")
                                    
                                    # 测试不同的匹配方式
                                    test_conditions = [
                                        ('net' in source_lower, "包含 'net'"),
                                        (source_lower == 'net', "等于 'net'"),
                                        (source_lower.strip() == 'net', "去空格后等于 'net'"),
                                        (source_clean == 'Net', "等于 'Net'"),
                                        (source_clean.lower() == 'net', "转小写等于 'net'")
                                    ]
                                    
                                    print(f"\n🧪 匹配测试:")
                                    for condition, description in test_conditions:
                                        status = "✅" if condition else "❌"
                                        print(f"   {status} {description}: {condition}")
                                
                                if call_sign_index is not None and call_sign_index < len(cells):
                                    call_sign = cells[call_sign_index].get_text(strip=True)
                                    print(f"\n📞 呼号: '{call_sign}'")
                                
                                if duration_index is not None and duration_index < len(cells):
                                    duration_text = cells[duration_index].get_text(strip=True)
                                    print(f"⏱️  时长文本: '{duration_text}'")
                                
                                if time_index is not None and time_index < len(cells):
                                    time_text = cells[time_index].get_text(strip=True)
                                    print(f"🕐 时间文本: '{time_text}'")
                                
                                break
                    
                    break
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
    
    print("=" * 60)

if __name__ == '__main__':
    debug_data_extraction()