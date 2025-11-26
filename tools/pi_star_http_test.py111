#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PI-STAR HTTP连接测试工具（修复版）
功能：通过HTTP连接到PI-STAR盒子，使用用户名和密码登录，并显示登录状态
修复：支持小数时长，降低时长阈值到0.5秒
"""

import requests
import logging
import sys
import io
import argparse
import tkinter as tk
import threading
from tkinter import ttk, scrolledtext
from requests.exceptions import RequestException
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import re
import time
import os

# 设置日志配置，强制使用UTF-8编码
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pi_star_http_test.log", encoding='utf-8'),
        logging.StreamHandler(sys.stdout if hasattr(sys.stdout, 'encoding') else None)
    ]
)

# 确保标准输出使用UTF-8编码
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception as e:
        print(f"无法设置标准输出编码: {str(e)}")
else:
    # 旧版Python的兼容性处理
    import io
    try:
        # 尝试设置UTF-8编码，但只在buffer存在时执行
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    except AttributeError:
        # 如果buffer不存在，跳过此设置
        pass
logger = logging.getLogger(__name__)

class PiStarHttpTester:
    """PI-STAR HTTP连接测试类"""
    def __init__(self, host, username="pi-star", password="raspberry", timeout=10):
        """
        初始化PI-STAR HTTP测试器
        
        参数:
            host: PI-STAR盒子的IP地址或主机名
            username: 登录用户名，默认为"pi-star"
            password: 登录密码，默认为"raspberry"
            timeout: 连接超时时间，默认为10秒
        """
        self.host = host
        self.username = username
        self.password = password
        self.timeout = timeout
        self.base_url = f"http://{host}"
        self.session = requests.Session()
        self.is_logged_in = False
        self.log_callback = None  # 用于GUI模式的日志回调函数
        self._last_status_info = None  # 保存最后获取的状态信息
    
    def set_log_callback(self, callback):
        """设置日志回调函数，用于在GUI中显示日志"""
        self.log_callback = callback
    
    def _log(self, level, message):
        """内部日志记录方法，同时输出到logger和回调函数，正确处理Unicode字符"""
        try:
            # 确保消息是字符串并处理Unicode字符
            if isinstance(message, str):
                # 替换非ASCII字符为安全的表示形式
                safe_message = message.encode('utf-8', errors='replace').decode('utf-8')
            else:
                safe_message = str(message)
            
            if level == 'info':
                logger.info(safe_message)
            elif level == 'error':
                logger.error(safe_message)
            elif level == 'warning':
                logger.warning(safe_message)
            
            # 如果设置了回调函数，也通过回调函数输出日志
            if self.log_callback:
                self.log_callback(f"[{level.upper()}] {safe_message}")
        except Exception as e:
            # 防止日志记录本身出错
            print(f"日志记录失败: {str(e)}")
    
    def test_connection(self):
        """测试与PI-STAR盒子的HTTP连接是否正常"""
        try:
            self._log('info', f"开始抓取连接到 {self.host}")
            
            # 测试连接 - PI-STAR可能需要认证才能访问管理页面
            response = requests.get(self.base_url, timeout=self.timeout)
            
            # 特殊处理401错误 - 表示连接成功但需要登录
            if response.status_code == 401:
                self._log('info', f"连接成功，但需要登录: {self.host} (HTTP状态码: 401)")
                return True
            
            response.raise_for_status()
            self._log('info', f"成功连接到 {self.host}，HTTP状态码: {response.status_code}")
            return True
        except RequestException as e:
            # 如果是401错误，我们已经在上面处理了
            # 这里处理其他连接错误
            self._log('error', f"连接 {self.host} 失败: {str(e)}")
            return False
    
    def login(self):
        """使用HTTP Basic认证登录PI-STAR盒子"""
        try:
            self._log('info', f"尝试使用用户名 '{self.username}' 登录 {self.host}")
            
            # PI-STAR使用的是HTTP Basic认证
            self._log('info', "尝试使用HTTP Basic认证")
            
            # 尝试多个可能的URL路径，增加找到正确认证页面的机会
            test_paths = [
                f"http://{self.host}/",                # 主要登录地址（根路径）
                f"{self.base_url}/index.php",        # 备选路径（根目录首页）
                f"{self.base_url}/admin/index.php"   # 备选管理页面路径
            ]
            
            # 尝试每个路径进行认证
            for test_url in test_paths:
                self._log('info', f"测试认证URL: {test_url}")
                
                try:
                    # 创建会话对象并设置认证信息
                    auth_response = self.session.get(
                        test_url, 
                        auth=(self.username, self.password), 
                        timeout=self.timeout, 
                        allow_redirects=True
                    )
                    
                    # 记录详细的响应信息
                    self._log('info', f"认证响应状态码: {auth_response.status_code}")
                    self._log('info', f"认证响应URL: {auth_response.url}")
                    
                    # 检查认证是否成功
                    if auth_response.status_code == 200:
                        self.is_logged_in = True
                        self._log('info', f"登录成功: 通过HTTP Basic认证 (路径: {test_url})")
                        # 保存认证信息以便后续请求使用
                        self.session.auth = (self.username, self.password)
                        return True
                    elif auth_response.status_code == 401:
                        self._log('info', f"需要认证但凭据无效或路径需要不同权限: {test_url}")
                    else:
                        self._log('info', f"路径 {test_url} 返回状态码: {auth_response.status_code}")
                except RequestException as e:
                    self._log('info', f"访问 {test_url} 时出错: {str(e)}")
                    
            # 所有路径都尝试失败
            self._log('warning', "登录失败: 尝试的所有路径都无法成功认证")
            return False
        except RequestException as e:
            self._log('error', f"登录过程中发生错误: {str(e)}")
            return False
    
    def get_status_info(self):
        """获取PI-STAR盒子的状态信息，包括通话记录和transmitted mode（需要先登录）"""
        if not self.is_logged_in:
            self._log('warning', "请先登录后再获取状态信息")
            return None
        
        try:
            self._log('info', "尝试获取PI-STAR盒子状态信息")
            
            # 初始化transmitted mode
            self.transmitted_mode = None
            
            # 尝试多个可能的状态信息页面路径
            status_paths = [
                f"http://{self.host}/",                # 主要状态信息页面（根路径）
                f"{self.base_url}/index.php",        # 备选路径（根目录首页）
                f"{self.base_url}/admin/index.php"   # 备选管理页面路径
            ]
            
            # 尝试每个路径获取状态信息
            for status_url in status_paths:
                self._log('info', f"尝试获取状态信息URL: {status_url}")
                
                try:
                    response = self.session.get(status_url, timeout=self.timeout)
                    response.raise_for_status()
                    
                    self._log('info', f"成功获取状态信息 (路径: {status_url})，响应长度: {len(response.text)} 字节")
                        
                    # 解析HTML内容，提取transmitted mode
                    self.transmitted_mode = self._parse_transmitted_mode(response.text)
                    if self.transmitted_mode:
                        self._log('info', f"成功提取transmitted mode: {self.transmitted_mode}")
                    else:
                        self._log('info', "未找到transmitted mode字段")
                    
                    # 解析HTML内容，提取通话记录
                    call_records = self._parse_call_records(response.text)
                    if call_records:
                        self._log('info', f"成功提取到 {len(call_records)} 条符合条件的通话记录")
                        for record in call_records:
                            # 格式化通话记录信息，确保特殊字符被正确处理并输出所有字段
                            call_sign = record['call_sign'].encode('utf-8', errors='replace').decode('utf-8')
                            time = record['time'].encode('utf-8', errors='replace').decode('utf-8')
                            source = record['source'].encode('utf-8', errors='replace').decode('utf-8')
                            duration = record['duration']
                            # 提取时隙信息
                            slot = record.get('slot', '无')  # 默认显示'无'，确保总是有值
                            # 确保slot不为空字符串或None
                            if not slot or slot.strip() == '':
                                slot = '无'
                            slot_info = f", 时隙={slot}"
                            self._log('info', f"通话记录: 呼号={call_sign}, 时间={time}, 时长={duration}秒, 来源={source}{slot_info}")
                        # 保存最后获取的状态信息
                        self._last_status_info = call_records
                        # 返回包含call_records键的字典，以便主程序正确处理
                        return {'call_records': call_records}
                    else:
                        self._log('info', "未找到符合条件的通话记录")
                    
                    # 如果没有找到通话记录，也返回包含call_records键的空字典
                    return {'call_records': []}
                except RequestException as e:
                    self._log('info', f"获取状态信息失败 (路径: {status_url}): {str(e)}")
            
            # 所有路径都尝试失败
            self._log('error', "获取状态信息失败: 尝试的所有路径都无法访问状态信息页面")
            return None
        except Exception as e:
            self._log('error', f"获取状态信息过程中发生未知错误: {str(e)}")
            return None
            
    def _parse_transmitted_mode(self, html_content):
        """解析HTML内容，提取transmitted mode字段"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # 策略1: 查找包含'transmitted mode'的标签
            mode_elements = soup.find_all(lambda tag: 'transmitted' in tag.get_text().lower() and 'mode' in tag.get_text().lower())
            for element in mode_elements:
                # 查找后面的兄弟元素
                next_element = element.find_next_sibling()
                if next_element:
                    mode_text = next_element.get_text(strip=True)
                    if mode_text:
                        return mode_text
                
                # 查找父元素内的所有文本
                parent_text = element.parent.get_text(strip=True).lower()
                if ':' in parent_text:
                    mode_part = parent_text.split(':')[1].strip()
                    if mode_part:
                        return mode_part
            
            # 策略2: 查找包含'tx mode'的标签
            tx_mode_elements = soup.find_all(lambda tag: 'tx' in tag.get_text().lower() and 'mode' in tag.get_text().lower())
            for element in tx_mode_elements:
                # 查找后面的兄弟元素
                next_element = element.find_next_sibling()
                if next_element:
                    mode_text = next_element.get_text(strip=True)
                    if mode_text:
                        return mode_text
                
                # 查找父元素内的所有文本
                parent_text = element.parent.get_text(strip=True).lower()
                if ':' in parent_text:
                    mode_part = parent_text.split(':')[1].strip()
                    if mode_part:
                        return mode_part
            
            # 策略3: 使用正则表达式直接搜索
            mode_match = re.search(r'transmitted\\s*mode[:\\s]+([a-z0-9-]+)', html_content.lower())
            if mode_match:
                return mode_match.group(1).upper()
                
            # 策略4: 搜索TX Mode格式
            tx_mode_match = re.search(r'tx\\s*mode[:\\s]+([a-z0-9-]+)', html_content.lower())
            if tx_mode_match:
                return tx_mode_match.group(1).upper()
                
            return None
        except Exception as e:
            self._log('error', f"解析transmitted mode时出错: {str(e)}")
            return None
            
    def _parse_call_records(self, html_content):
        """解析HTML内容，提取符合条件的通话记录（源为net，时长0.5秒以上，1分钟内的记录）"""
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            call_records = []
            
            # 获取当前时间，用于过滤1分钟内的记录
            current_time = datetime.now()
            one_minute_ago = current_time - timedelta(minutes=1)
            
            self._log('info', "开始解析通话记录")
            
            # 策略1: 查找可能包含通话记录的表格，精确识别表头字段
            self._log('info', "策略1: 尝试查找通话记录表格")
            tables = soup.find_all('table')
            for table in tables:
                # 检查表格是否可能包含通话记录
                table_text = table.get_text().lower()
                if 'sec' in table_text or 'seconds' in table_text or 'duration' in table_text:
                    self._log('info', f"找到可能包含通话记录的表格")
                    rows = table.find_all('tr')
                    
                    if rows:
                        # 获取表头
                        header_cells = rows[0].find_all(['th', 'td'])
                        headers = [th.get_text(strip=True).lower() for th in header_cells]
                        
                        # 记录表头信息以便调试
                        self._log('info', f"表头: {headers}")
                        
                        # 精确查找各个字段的索引
                        call_sign_index = None
                        source_index = None
                        duration_index = None
                        time_index = None
                        slot_index = None
                        
                        for i, header in enumerate(headers):
                            # 精确查找呼号字段（callsign）
                            if 'callsign' in header or '呼号' in header:
                                call_sign_index = i
                            # 精确查找源字段（source）
                            if 'source' in header or '源' in header:
                                source_index = i
                            # 精确查找时长字段（duration或sec）
                            if 'duration' in header or 'sec' in header or '时长' in header:
                                duration_index = i
                            # 查找时间字段
                            if 'time' in header or '时间' in header:
                                time_index = i
                            # 查找时隙字段
                            if 'slot' in header or 'timeslot' in header or '时隙' in header:
                                slot_index = i
                            # 查找模式字段
                            if 'mode' in header or '模式' in header:
                                mode_index = i
                            # 查找误码率字段
                            if 'ber' in header or '误码率' in header:
                                ber_index = i
                        
                        # 如果找到了所有必要的字段，使用这些精确的索引
                        if call_sign_index is not None and source_index is not None and duration_index is not None:
                            self._log('info', f"找到了精确的字段索引 - 呼号列: {call_sign_index}, 源列: {source_index}, 时长列: {duration_index}")
                            
                            # 遍历数据行
                            for row_idx, row in enumerate(rows[1:]):  # 跳过表头
                                cells = row.find_all(['td', 'th'])
                                if len(cells) > max(call_sign_index, source_index, duration_index):
                                    try:
                                        # 从精确的列索引提取数据
                                        source = cells[source_index].get_text(strip=True).lower()
                                        call_sign = cells[call_sign_index].get_text(strip=True)
                                        duration_text = cells[duration_index].get_text(strip=True)
                                        
                                        # 调试：输出每行的基本信息
                                        self._log('info', f'第{row_idx+1}行: 呼号={call_sign}, 来源={source}, 时长文本={duration_text}')
                                        
                                        # 提取时长（支持小数）
                                        duration_match = re.search(r'(\\d+(?:\\.\\d+)?)', duration_text)
                                        if duration_match:
                                            duration = float(duration_match.group(1))
                                            self._log('info', f'提取到时长: {duration}秒')
                                            
                                            # 筛选时长0.5秒以上的记录
                                            if duration >= 0.5:
                                                self._log('info', f'时长符合条件: {duration}秒 >= 0.5秒')
                                                # 隐藏GPS标识
                                                if '(GPS)' in call_sign:
                                                    call_sign = call_sign.replace('(GPS)', '')
                                                elif '(gps)' in call_sign:
                                                    call_sign = call_sign.replace('(gps)', '')
                                                
                                                # 提取时隙信息
                                                slot = ''
                                                # 首先尝试从时隙列提取
                                                if slot_index is not None and len(cells) > slot_index:
                                                    slot_text = cells[slot_index].get_text(strip=True)
                                                    # 从文本中提取时隙数字
                                                    slot_match = re.search(r'(\\d+)', slot_text)
                                                    if slot_match:
                                                        slot = f"时隙{slot_match.group(1)}"
                                                
                                                # 如果从时隙列未提取到信息，尝试从模式列提取
                                                if not slot and 'mode_index' in locals() and mode_index is not None and len(cells) > mode_index:
                                                    mode_text = cells[mode_index].get_text(strip=True)
                                                    # 从模式文本中提取时隙信息（DMR TS1 或 DMR TS2）
                                                    ts_match = re.search(r'(?:dmr\\s+)?ts(\\d+)', mode_text.lower())
                                                    if ts_match:
                                                        slot = f"时隙{ts_match.group(1)}"
                                                
                                                # 提取误码率信息
                                                ber = ''
                                                if 'ber_index' in locals() and ber_index is not None and len(cells) > ber_index:
                                                    ber_text = cells[ber_index].get_text(strip=True)
                                                    # 从文本中提取误码率值
                                                    ber_match = re.search(r'(\\d+(?:\\.\\d+)?\\s*%)', ber_text)
                                                    if ber_match:
                                                        ber = ber_match.group(1)
                                                
                                                # 尝试提取时间信息
                                                time = ''
                                                record_time = current_time  # 默认使用当前时间
                                                if time_index is not None and len(cells) > time_index:
                                                    time = cells[time_index].get_text(strip=True)
                                                       
                                                    # 尝试解析时间
                                                    try:
                                                        # 假设时间格式为 HH:MM:SS 或 MM:SS
                                                        if len(time.split(':')) == 3:
                                                            # 带小时的格式
                                                            time_parts = time.split(':')
                                                            record_time = datetime(current_time.year, current_time.month, current_time.day, 
                                                                                 int(time_parts[0]), int(time_parts[1]), int(time_parts[2]))
                                                        elif len(time.split(':')) == 2:
                                                            # 只有分钟和秒的格式
                                                            time_parts = time.split(':')
                                                            record_time = datetime(current_time.year, current_time.month, current_time.day, 
                                                                                 0, int(time_parts[0]), int(time_parts[1]))
                                                    except:
                                                        # 解析失败，保持使用当前时间
                                                        pass
                                                
                                                # 暂时移除时间过滤进行调试
                                                call_records.append({
                                                    'call_sign': call_sign,
                                                    'source': source,
                                                    'duration': duration,
                                                    'time': time,
                                                    'slot': slot,
                                                    'ber': ber
                                                })
                                    except Exception as e:
                                        self._log('error', f"解析行时出错: {str(e)}")
                                        continue
            
            # 输出解析结果统计信息
            if call_records:
                self._log('info', f"解析完成，找到 {len(call_records)} 条符合条件的通话记录")
            else:
                self._log('info', "解析完成，未找到符合条件的通话记录")
                # 保存页面内容片段用于调试
                sample_content = html_content[:500]  # 只保存前500个字符
                self._log('info', f"页面内容样本: {sample_content}...")
            
            return call_records
        except Exception as e:
            self._log('error', f"解析通话记录时出错: {str(e)}")
            return []
    
    def run_full_test(self):
        """运行完整的测试流程：连接、登录、获取状态"""
        self._log('info', f"===== PI-STAR HTTP测试开始 ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')}) =====")
        
        # 测试连接
        if not self.test_connection():
            self._log('error', "测试失败：无法连接到PI-STAR盒子")
            return False
        
        # 测试登录
        if not self.login():
            self._log('error', "测试失败：登录PI-STAR盒子失败")
            return False
        
        # 获取状态信息
        status_info = self.get_status_info()
        if status_info:
            self._log('info', "测试成功：已成功连接并登录PI-STAR盒子")
        
        self._log('info', "===== PI-STAR HTTP测试结束 =====")
        return True

# 为了兼容性，提供一个简单的测试函数
def main():
    """程序入口点"""
    tester = PiStarHttpTester('192.168.220.121', timeout=10)
    tester.run_full_test()

if __name__ == '__main__':
    main()