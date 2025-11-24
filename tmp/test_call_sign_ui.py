import tkinter as tk
from tkinter import ttk
import sqlite3
import re
from call_sign_province_mapper import call_sign_province_mapper

class TestCallSignUI:
    def __init__(self, root):
        self.root = root
        self.root.title("呼号输入测试")
        self.root.geometry("500x400")
        
        # 模拟roll_call_app.py中的变量和标志
        self.updating_call_sign = False
        self.call_sign_var = tk.StringVar()
        self.province_var = tk.StringVar()
        self.city_var = tk.StringVar()
        
        # 创建输入框，宽度设置为7（与原代码相同）
        ttk.Label(root, text="呼号:").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        self.call_sign_entry = ttk.Entry(root, textvariable=self.call_sign_var, width=7)
        self.call_sign_entry.grid(row=0, column=1, padx=10, pady=10, sticky=tk.W)
        
        # 显示当前长度
        self.length_label = ttk.Label(root, text="当前长度: 0")
        self.length_label.grid(row=0, column=2, padx=10, pady=10, sticky=tk.W)
        
        # 结果显示
        ttk.Label(root, text="省份:").grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
        self.province_entry = ttk.Entry(root, textvariable=self.province_var, state='readonly')
        self.province_entry.grid(row=1, column=1, padx=10, pady=10, sticky=tk.W)
        
        # 日志输出
        ttk.Label(root, text="日志:").grid(row=2, column=0, padx=13, pady=8, sticky=tk.NW)
        self.log_text = tk.Text(root, height=10, width=40)
        self.log_text.grid(row=2, column=1, padx=10, pady=5, sticky=tk.NW)
        
        # 绑定事件
        self.call_sign_var.trace_add("write", self.on_call_sign_change)
        
        # 测试按钮
        ttk.Button(root, text="测试5位呼号", command=lambda: self.test_call_sign("BA1AA")).grid(row=3, column=0, padx=10, pady=10)
        ttk.Button(root, text="测试6位呼号", command=lambda: self.test_call_sign("BH2VLQ")).grid(row=3, column=1, padx=10, pady=10)
        
        # 港澳台呼号测试按钮
        ttk.Button(root, text="测试台湾呼号", command=lambda: self.test_call_sign("BV2AA")).grid(row=4, column=0, padx=10, pady=10)
        ttk.Button(root, text="测试香港呼号", command=lambda: self.test_call_sign("VS2CC")).grid(row=4, column=1, padx=10, pady=10)
        ttk.Button(root, text="测试澳门呼号", command=lambda: self.test_call_sign("XX2EE")).grid(row=5, column=0, padx=10, pady=10)
        ttk.Button(root, text="测试BD呼号", command=lambda: self.test_call_sign("BD1BB")).grid(row=5, column=1, padx=10, pady=10)
        
    def log(self, message):
        """添加日志信息"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        
    def test_call_sign(self, call_sign):
        """测试特定呼号"""
        self.log(f"测试呼号: {call_sign} ({len(call_sign)}位)")
        self.call_sign_var.set(call_sign)
        
    def on_call_sign_change(self, *args):
        """模拟on_call_sign_change方法的行为"""
        if self.updating_call_sign:
            self.log("  跳过自动更新的处理")
            return
            
        call_sign = self.call_sign_var.get().strip()
        current_length = len(call_sign)
        self.length_label.config(text=f"当前长度: {current_length}")
        
        self.log(f"  呼号变化: '{call_sign}' (长度: {current_length})")
        self.log(f"  原始值: '{self.call_sign_var.get()}'")
        
        # 模拟转换为大写的逻辑
        if call_sign and call_sign != call_sign.upper():
            self.log(f"  转换为大写: '{call_sign.upper()}'")
            self.updating_call_sign = True
            self.call_sign_var.set(call_sign.upper())
            self.updating_call_sign = False
            call_sign = self.call_sign_var.get().strip()
            self.log(f"  更新后的值: '{call_sign}'")
            
        # 模拟识别省份的逻辑
        if not call_sign:
            self.province_var.set("")
            self.log("  清空省份信息")
        else:
            # 模拟省份识别（这里简单处理）
            province = self.simulate_recognize_province(call_sign)
            self.province_var.set(province)
            self.log(f"  识别省份: {province}")
            
            # 输出调试信息
            if len(call_sign) >= 4:
                region_code = call_sign[2:4].upper()
                self.log(f"  第3-4位字符: '{region_code}'")
                
    def simulate_recognize_province(self, call_sign):
        """模拟省份识别，结合实际的省份识别模块"""
        # 直接使用实际的省份识别模块进行测试
        try:
            return call_sign_province_mapper.recognize_province(call_sign)
        except Exception as e:
            self.log(f"  识别错误: {str(e)}")
            # 如果识别模块出错，使用备用的模拟映射
            if not call_sign or len(call_sign) < 2:
                return "未知省份"
            
            # 模拟的省份映射，包括港澳台呼号
            mock_map = {
                # 港澳台呼号映射
                'BV': '台湾省',
                'BX': '台湾省',
                'VS': '香港特别行政区',
                'VR': '香港特别行政区',
                'XX': '澳门特别行政区',
                
                # 大陆呼号映射
                '1A': '北京市',
                '2V': '辽宁省',
                'N2': '黑龙江省',
                'BD': '北京市',
                'BN': '台湾省'
            }
            
            # 首先尝试第1-2位匹配（适用于港澳台呼号）
            if len(call_sign) >= 2:
                first_two_chars = call_sign[:2].upper()
                if first_two_chars in mock_map:
                    return mock_map[first_two_chars]
                    
            # 然后尝试第3-4位匹配（适用于大陆呼号）
            if len(call_sign) >= 4:
                region_code = call_sign[2:4].upper()
                if region_code in mock_map:
                    return mock_map[region_code]
                    
            return "未知省份"

if __name__ == "__main__":
    root = tk.Tk()
    app = TestCallSignUI(root)
    root.mainloop()