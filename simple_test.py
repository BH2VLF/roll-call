#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import logging
import re
from datetime import datetime, timedelta
from bs4 import BeautifulSoup

# 设置日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_pistar_simple():
    """简化的PI-STAR测试函数"""
    host = '192.168.220.121'
    username = 'pi-star'
    password = 'raspberry'
    
    try:
        # 创建会话
        session = requests.Session()
        
        # 测试连接
        logger.info(f"开始连接到 {host}")
        response = session.get(f"http://{host}", timeout=10)
        logger.info(f"连接成功，状态码: {response.status_code}")
        
        # 登录
        logger.info(f"尝试登录，用户名: {username}")
        auth_response = session.get(f"http://{host}", auth=(username, password), timeout=10)
        logger.info(f"登录响应状态码: {auth_response.status_code}")
        
        if auth_response.status_code == 200:
            logger.info("登录成功")
            
            # 获取页面内容
            html_content = auth_response.text
            logger.info(f"页面内容长度: {len(html_content)} 字节")
            
            # 解析HTML
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 查找表格
            tables = soup.find_all('table')
            logger.info(f"找到 {len(tables)} 个表格")
            
            for i, table in enumerate(tables):
                table_text = table.get_text().lower()
                if 'sec' in table_text or 'duration' in table_text:
                    logger.info(f"表格 {i+1} 可能包含通话记录")
                    rows = table.find_all('tr')
                    logger.info(f"表格有 {len(rows)} 行")
                    
                    if rows:
                        # 检查表头
                        header_cells = rows[0].find_all(['th', 'td'])
                        headers = [th.get_text(strip=True).lower() for th in header_cells]
                        logger.info(f"表头: {headers}")
                        
                        # 查找列索引
                        call_sign_index = None
                        source_index = None
                        duration_index = None
                        
                        for j, header in enumerate(headers):
                            if 'callsign' in header or '呼号' in header:
                                call_sign_index = j
                            if 'source' in header or '源' in header:
                                source_index = j
                            if 'duration' in header or 'sec' in header or '时长' in header:
                                duration_index = j
                        
                        logger.info(f"列索引 - 呼号: {call_sign_index}, 来源: {source_index}, 时长: {duration_index}")
                        
                        # 解析数据行
                        if call_sign_index is not None and duration_index is not None:
                            for row_idx, row in enumerate(rows[1:]):  # 跳过表头
                                cells = row.find_all(['td', 'th'])
                                if len(cells) > max(call_sign_index, duration_index):
                                    try:
                                        call_sign = cells[call_sign_index].get_text(strip=True)
                                        duration_text = cells[duration_index].get_text(strip=True)
                                        source = cells[source_index].get_text(strip=True).lower() if source_index is not None else ''
                                        
                                        logger.info(f"第{row_idx+1}行: 呼号={call_sign}, 来源={source}, 时长文本={duration_text}")
                                        
                                        # 提取时长数字（支持小数）
                                        duration_match = re.search(r'(\d+(?:\.\d+)?)', duration_text)
                                        if duration_match:
                                            duration = float(duration_match.group(1))
                                            logger.info(f"提取到时长: {duration}秒")
                                            
                                            # 显示所有0.5秒以上的记录
                                            if duration >= 0.5:
                                                logger.info(f"*** 找到有效记录: 呼号={call_sign}, 来源={source}, 时长={duration}秒 ***")
                                    except Exception as e:
                                        logger.error(f"解析行 {row_idx+1} 时出错: {str(e)}")
                        else:
                            logger.warning("未找到必要的列索引")
        else:
            logger.error("登录失败")
            
    except Exception as e:
        logger.error(f"测试过程中出错: {str(e)}")

if __name__ == '__main__':
    test_pistar_simple()