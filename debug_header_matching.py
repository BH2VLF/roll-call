#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试表头匹配过程
"""

import requests
from bs4 import BeautifulSoup

def debug_header_matching():
    """调试表头匹配"""
    
    print("=" * 60)
    print("调试表头匹配过程")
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
                        
                        print(f"\n📋 表头分析:")
                        for i, header in enumerate(headers):
                            print(f"   列 {i+1}: '{header}'")
                        
                        print(f"\n🔍 字段匹配测试:")
                        
                        # 测试每个字段的匹配逻辑
                        field_tests = [
                            ('callsign', ['callsign', '呼号']),
                            ('source', ['source', '源']),
                            ('duration', ['duration', 'sec', '时长']),
                            ('time', ['time', '时间']),
                            ('slot', ['slot', 'timeslot', '时隙']),
                            ('mode', ['mode', '模式']),
                            ('ber', ['ber', '误码率'])
                        ]
                        
                        for field_name, keywords in field_tests:
                            matched_index = None
                            matched_keyword = None
                            
                            for i, header in enumerate(headers):
                                header_lower = header.lower()
                                for keyword in keywords:
                                    if keyword in header_lower:
                                        matched_index = i
                                        matched_keyword = keyword
                                        break
                                
                                if matched_index is not None:
                                    break
                            
                            if matched_index is not None:
                                print(f"   ✅ {field_name}: 列 {matched_index+1} (匹配关键词: '{matched_keyword}')")
                            else:
                                print(f"   ❌ {field_name}: 未匹配")
                        
                        # 显示 BH2VLF 行的详细数据
                        print(f"\n📄 BH2VLF 行数据:")
                        for row_idx, row in enumerate(rows[1:], 1):  # 跳过表头
                            row_text = row.get_text()
                            if 'BH2VLF' in row_text:
                                cells = row.find_all(['td', 'th'])
                                cell_texts = [cell.get_text(strip=True) for cell in cells]
                                
                                for i, cell_text in enumerate(cell_texts):
                                    if cell_text:  # 只显示非空单元格
                                        print(f"   列 {i+1}: '{cell_text}'")
                                break
                    
                    break
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
    
    print("=" * 60)

if __name__ == '__main__':
    debug_header_matching()