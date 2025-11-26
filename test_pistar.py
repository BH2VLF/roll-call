#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from tools.pi_star_http_test import PiStarHttpTester

def main():
    # 创建测试器实例
    tester = PiStarHttpTester('192.168.220.121', timeout=10)

    # 设置日志输出到控制台
    tester._log('info', '开始测试...')

    # 测试连接
    if tester.test_connection():
        tester._log('info', '连接成功')
        
        # 尝试登录
        if tester.login():
            tester._log('info', '登录成功')
            
            # 获取状态信息
            status_info = tester.get_status_info()
            if status_info and 'call_records' in status_info:
                tester._log('info', f'找到 {len(status_info["call_records"])} 条通话记录')
            else:
                tester._log('info', '未找到通话记录')
        else:
            tester._log('info', '登录失败')
    else:
        tester._log('info', '连接失败')

if __name__ == '__main__':
    main()