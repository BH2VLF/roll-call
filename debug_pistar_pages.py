#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试 PI-STAR 所有可能页面的通话记录
"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime

def debug_pistar_pages():
    """调试 PI-STAR 所有可能页面"""
    
    print("=" * 60)
    print("调试 PI-STAR 所有可能页面的通话记录")
    print("=" * 60)
    
    base_url = "http://192.168.220.121"
    username = "pi-star"
    password = "raspberry"
    
    # 可能包含通话记录的页面路径
    possible_paths = [
        "/",                    # 主页
        "/index.php",          # 主页PHP
        "/admin/",             # 管理页面
        "/admin/index.php",    # 管理主页
        "/admin/configure.php", # 配置页面
        "/admin/live_log.php",  # 实时日志
        "/admin/history.php",   # 历史记录
        "/mmdvmhost/",         # MMDVMHost页面
        "/mmdvmhost/index.php", # MMDVMHost主页
        "/tools.php",          # 工具页面
    ]
    
    session = requests.Session()
    session.auth = (username, password)
    
    print(f"🔍 检查 {len(possible_paths)} 个可能包含通话记录的页面...")
    
    found_records = []
    
    for path in possible_paths:
        url = base_url + path
        print(f"\n📄 检查页面: {url}")
        
        try:
            response = session.get(url, timeout=10)
            
            if response.status_code == 200:
                print(f"✅ 成功访问 (状态码: {response.status_code}, 内容长度: {len(response.text)})")
                
                html_content = response.text
                
                # 搜索 BH2VLF
                if 'BH2VLF' in html_content:
                    print(f"🎯 在页面中找到了 BH2VLF!")
                    
                    # 提取包含 BH2VLF 的上下文
                    lines = html_content.split('\n')
                    for i, line in enumerate(lines):
                        if 'BH2VLF' in line:
                            print(f"   位置: 第{i+1}行")
                            print(f"   内容: {line.strip()}")
                            
                            # 显示前后3行作为上下文
                            for j in range(max(0, i-3), min(len(lines), i+4)):
                                if j != i:
                                    context_line = lines[j].strip()
                                    if context_line:
                                        print(f"   上下文 {j-i+1}: {context_line}")
                            break
                    
                    found_records.append((path, "BH2VLF"))
                
                # 搜索 NET
                net_matches = re.findall(r'NET', html_content, re.IGNORECASE)
                if net_matches:
                    print(f"🌐 在页面中找到了 {len(net_matches)} 个 NET")
                    found_records.append((path, f"NET x{len(net_matches)}"))
                
                # 搜索表格结构
                soup = BeautifulSoup(html_content, 'html.parser')
                tables = soup.find_all('table')
                
                if tables:
                    print(f"📊 找到 {len(tables)} 个表格")
                    
                    for table_idx, table in enumerate(tables):
                        table_text = table.get_text().lower()
                        
                        # 检查表格是否可能包含通话记录
                        if any(keyword in table_text for keyword in ['call', 'duration', 'sec', 'time', 'source']):
                            print(f"   表格 {table_idx+1}: 可能包含通话记录")
                            
                            rows = table.find_all('tr')
                            if rows:
                                print(f"   表格 {table_idx+1}: {len(rows)} 行")
                                
                                # 显示前几行的内容
                                for row_idx, row in enumerate(rows[:5]):
                                    cells = row.find_all(['td', 'th'])
                                    cell_texts = [cell.get_text(strip=True) for cell in cells]
                                    if any(cell_texts):  # 只显示非空行
                                        print(f"     行 {row_idx+1}: {' | '.join(cell_texts)}")
                
            else:
                print(f"❌ 访问失败 (状态码: {response.status_code})")
                
        except Exception as e:
            print(f"❌ 访问出错: {e}")
    
    print(f"\n" + "=" * 60)
    print(f"📋 调试总结:")
    print(f"   检查页面数: {len(possible_paths)}")
    print(f"   找到记录的页面: {len(found_records)}")
    
    if found_records:
        print(f"\n🎯 找到的记录:")
        for path, record_type in found_records:
            print(f"   {path}: {record_type}")
    else:
        print(f"\n❌ 没有找到 BH2VLF 或 NET 记录")
        print(f"   可能原因:")
        print(f"   1. 当前没有活跃的通话记录")
        print(f"   2. 记录已超过时间窗口")
        print(f"   3. 需要特殊的访问权限")
        print(f"   4. 页面结构已更改")
    
    print("=" * 60)

if __name__ == '__main__':
    debug_pistar_pages()