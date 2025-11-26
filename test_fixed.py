#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from tools.pi_star_http_test_fixed import PiStarHttpTester

def main():
    tester = PiStarHttpTester('192.168.220.121', timeout=10)
    
    if tester.test_connection():
        print("连接成功")
        
        if tester.login():
            print("登录成功")
            
            status_info = tester.get_status_info()
            if status_info and 'call_records' in status_info:
                print(f'找到 {len(status_info["call_records"])} 条通话记录')
                for record in status_info['call_records']:
                    print(f'  - {record["call_sign"]}: {record["duration"]}秒 (来源: {record["source"]})')
            else:
                print('未找到通话记录')
        else:
            print("登录失败")
    else:
        print("连接失败")

if __name__ == '__main__':
    main()