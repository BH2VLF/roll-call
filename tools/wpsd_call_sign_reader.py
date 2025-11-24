#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WPSD呼号信息读取器
专门针对192.168.119.40的WPSD页面结构
"""

import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WPSDCallSignReader:
    def __init__(self, host="192.168.119.40", username="pi-star", password="raspberry"):
        self.host = host
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.base_url = f"http://{host}"
    
    def login(self):
        """登录WPSD"""
        try:
            logger.info(f"尝试登录WPSD: {self.host}")
            
            # 尝试HTTP Basic认证
            response = self.session.get(
                f"{self.base_url}/index.php",
                auth=(self.username, self.password),
                timeout=10
            )
            
            if response.status_code == 200:
                # 检查是否真的登录成功（不是返回登录页面）
                if 'login' not in response.text.lower() and 'password' not in response.text.lower():
                    logger.info("登录成功")
                    return True
            
            logger.warning("登录失败")
            return False
            
        except Exception as e:
            logger.error(f"登录过程中出错: {str(e)}")
            return False
    
    def get_gateway_activity(self):
        """获取网关活动数据"""
        try:
            # 直接访问网关活动API端点
            logger.info("获取网关活动数据...")
            
            # 1. 获取最后听到的通话记录
            last_heard_response = self.session.get(f"{self.base_url}/mmdvmhost/last_heard_table.php", timeout=10)
            if last_heard_response.status_code == 200:
                logger.info("成功获取最后听到的通话记录")
                last_heard_content = last_heard_response.text
                
                # 保存用于调试
                with open('wpsd_last_heard.html', 'w', encoding='utf-8') as f:
                    f.write(last_heard_content)
                logger.info("最后听到记录已保存到 wpsd_last_heard.html")
                
                return last_heard_content
            else:
                logger.error(f"获取最后听到记录失败，状态码: {last_heard_response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"获取网关活动数据过程中出错: {str(e)}")
            return None
    
    def get_page_content(self):
        """获取页面内容"""
        try:
            response = self.session.get(f"{self.base_url}/index.php", timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                logger.error(f"获取页面失败，状态码: {response.status_code}")
                return None
        except Exception as e:
            logger.error(f"获取页面过程中出错: {str(e)}")
            return None
    
    def parse_call_signs(self, html_content):
        """解析呼号信息 - 只读取页面显示内容"""
        call_records = []
        
        if not html_content:
            return call_records
        
        # 预处理HTML内容，移除所有脚本、样式和非显示内容
        html_content = self._remove_scripts_and_styles(html_content)
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 策略1: 只查找页面中可见的表格数据
        logger.info("策略1: 查找页面显示表格")
        
        # 只查找body标签内的表格（排除head等非显示区域）
        body_tag = soup.find('body')
        if not body_tag:
            body_tag = soup
        
        tables = body_tag.find_all('table')
        
        for table_idx, table in enumerate(tables):
            logger.info(f"检查显示表格 {table_idx + 1}")
            
            # 获取表格的所有行
            rows = table.find_all('tr')
            if len(rows) < 2:
                continue
            
            # 获取表头 - 只读取显示文本
            header_cells = rows[0].find_all(['th', 'td'])
            headers = [cell.get_text(strip=True).lower() for cell in header_cells]
            logger.info(f"表格显示表头: {headers}")
            
            # 查找关键字段的索引
            call_sign_index = None
            time_index = None
            source_index = None
            duration_index = None
            mode_index = None
            
            for i, header in enumerate(headers):
                if any(keyword in header for keyword in ['呼号', 'callsign', 'call']):
                    call_sign_index = i
                if any(keyword in header for keyword in ['时间', 'time', 'timestamp']):
                    time_index = i
                if any(keyword in header for keyword in ['源', 'source', 'from']):
                    source_index = i
                if any(keyword in header for keyword in ['时长', 'duration', 'sec', 'seconds']):
                    duration_index = i
                if any(keyword in header for keyword in ['模式', 'mode']):
                    mode_index = i
            
            # 如果找到呼号列，解析数据行
            if call_sign_index is not None:
                logger.info(f"找到呼号列: {call_sign_index}")
                
                for row in rows[1:]:  # 跳过表头
                    cells = row.find_all(['td', 'th'])
                    
                    if len(cells) > call_sign_index:
                        call_sign = cells[call_sign_index].get_text(strip=True)
                        
                        # 验证呼号格式
                        if re.match(r'^[a-z]{1,3}[0-9][a-z]{1,3}$', call_sign, re.IGNORECASE):
                            # 提取时间
                            time_str = ''
                            if time_index is not None and len(cells) > time_index:
                                time_str = cells[time_index].get_text(strip=True)
                            
                            # 提取来源
                            source = ''
                            if source_index is not None and len(cells) > source_index:
                                source = cells[source_index].get_text(strip=True).lower()
                            
                            # 提取时长
                            duration = 0
                            if duration_index is not None and len(cells) > duration_index:
                                duration_text = cells[duration_index].get_text(strip=True)
                                duration_match = re.search(r'(\d+(?:\.\d+)?)', duration_text)
                                if duration_match:
                                    duration = float(duration_match.group(1))
                            
                            # 提取模式/时隙
                            slot = ''
                            if mode_index is not None and len(cells) > mode_index:
                                mode_text = cells[mode_index].get_text(strip=True)
                                ts_match = re.search(r'ts(\d+)', mode_text.lower())
                                if ts_match:
                                    slot = f"时隙{ts_match.group(1)}"
                            
                            # 只记录时长3秒以上的通话
                            if duration >= 3:
                                call_records.append({
                                    'call_sign': call_sign,
                                    'time': time_str,
                                    'source': source,
                                    'duration': duration,
                                    'slot': slot
                                })
                                logger.info(f"找到通话记录: {call_sign} - {time_str} - {duration}秒 - {source} - {slot}")
        
        # 策略2: 只读取页面显示文本中的呼号信息
        if not call_records:
            logger.info("策略2: 查找页面显示文本中的呼号")
            
            # 获取页面所有可见文本内容
            visible_text = body_tag.get_text(separator=' ', strip=True)
            
            # 清理文本内容，移除多余的空格
            visible_text = re.sub(r'\s+', ' ', visible_text).strip()
            
            logger.info(f"页面显示文本长度: {len(visible_text)} 字符")
            
            # 查找所有符合呼号格式的文本
            call_sign_pattern = r'\b[a-z]{1,3}[0-9][a-z]{1,3}\b'
            call_sign_matches = re.findall(call_sign_pattern, visible_text, re.IGNORECASE)
            
            logger.info(f"在页面显示文本中找到 {len(call_sign_matches)} 个可能的呼号")
            
            for call_sign in call_sign_matches:
                # 查找呼号周围的上下文，尝试提取相关信息
                context_pattern = f'.{{0,100}}{re.escape(call_sign)}.{{0,100}}'
                context_matches = re.findall(context_pattern, visible_text, re.IGNORECASE)
                
                for context in context_matches:
                    # 在上下文中查找时长信息
                    duration_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:sec|seconds|秒|s)', context.lower())
                    if duration_match:
                        duration = float(duration_match.group(1))
                        if duration >= 3:
                            # 查找时间信息
                            time_match = re.search(r'(\d{1,2}:\d{2}:\d{2}\s*(?:am|pm)?\s*\w+\s+\d+)', context)
                            time_str = time_match.group(0) if time_match else ''
                            
                            # 查找来源信息
                            source = 'net' if 'net' in context.lower() else 'rf' if 'rf' in context.lower() else ''
                            
                            # 查找时隙信息
                            slot_match = re.search(r'ts(\d+)', context.lower())
                            slot = f"时隙{slot_match.group(1)}" if slot_match else ''
                            
                            call_records.append({
                                'call_sign': call_sign,
                                'time': time_str,
                                'source': source,
                                'duration': duration,
                                'slot': slot
                            })
                            logger.info(f"显示文本中找到通话记录: {call_sign} - {duration}秒")
                            break
        
        return call_records
    
    def _remove_scripts_and_styles(self, html_content):
        """移除HTML中的脚本和样式标签，只保留页面数据"""
        # 移除script标签
        html_content = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
        
        # 移除style标签
        html_content = re.sub(r'<style[^>]*>.*?</style>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
        
        # 移除noscript标签
        html_content = re.sub(r'<noscript[^>]*>.*?</noscript>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
        
        # 移除注释
        html_content = re.sub(r'<!--.*?-->', '', html_content, flags=re.DOTALL)
        
        # 移除空的script和style标签
        html_content = re.sub(r'<script[^>]*/>', '', html_content, flags=re.IGNORECASE)
        html_content = re.sub(r'<style[^>]*/>', '', html_content, flags=re.IGNORECASE)
        
        # 移除JavaScript事件属性
        html_content = re.sub(r'\s+on\w+\s*=\s*["\'][^"\']*["\']', '', html_content, flags=re.IGNORECASE)
        
        logger.info("已移除脚本和样式标签，只保留页面数据")
        return html_content
    
    def run(self):
        """运行完整的网关活动读取流程"""
        logger.info("=== WPSD网关活动读取开始 ===")
        
        # 登录
        if not self.login():
            logger.error("登录失败，无法继续")
            return []
        
        # 获取网关活动数据
        gateway_content = self.get_gateway_activity()
        if not gateway_content:
            logger.error("获取网关活动数据失败")
            return []
        
        # 解析呼号信息
        call_records = self.parse_call_signs(gateway_content)
        
        # 输出结果
        if call_records:
            logger.info(f"=== 找到 {len(call_records)} 条通话记录 ===")
            for record in call_records:
                logger.info(f"呼号: {record['call_sign']}, 时间: {record['time']}, "
                           f"时长: {record['duration']}秒, 来源: {record['source']}, 时隙: {record['slot']}")
        else:
            logger.info("=== 未找到通话记录 ===")
            # 输出网关活动内容片段用于调试
            sample = gateway_content[:1000]
            logger.info(f"网关活动内容片段: {sample}")
        
        logger.info("=== WPSD网关活动读取结束 ===")
        return call_records

def main():
    """主函数"""
    reader = WPSDCallSignReader(host="192.168.119.40")
    call_records = reader.run()
    
    # 返回结果
    return call_records

if __name__ == "__main__":
    main()