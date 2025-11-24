#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快捷键功能测试脚本
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_shortcut_functionality():
    """测试快捷键功能"""
    # 创建测试窗口
    root = tk.Tk()
    root.title("快捷键功能测试")
    root.geometry("400x300")
    
    # 导入主应用类
    try:
        from roll_call_app import RollCallApp, DEFAULT_SHORTCUTS
        
        # 显示默认快捷键配置
        info_text = "默认快捷键配置：\n\n"
        for action, shortcut in DEFAULT_SHORTCUTS.items():
            action_names = {
                "fetch_call_sign": "抓取呼号",
                "add_record": "添加记录", 
                "delete_selected": "删除选中",
                "export_records": "生成表单",
                "clear_history": "清空历史",
                "show_history": "历史记录管理",
                "search_records": "历史点名查询"
            }
            info_text += f"{action_names.get(action, action)}: {shortcut}\n"
        
        info_text += "\n注意：实际快捷键功能需要在主程序中测试"
        
        # 显示信息
        label = ttk.Label(root, text=info_text, font=("SimHei", 10), justify=tk.LEFT)
        label.pack(padx=20, pady=20)
        
        # 测试按钮
        def test_main_app():
            try:
                # 尝试创建主应用实例
                app = RollCallApp(root)
                messagebox.showinfo("成功", "主应用类创建成功！\n快捷键功能已集成。")
            except Exception as e:
                messagebox.showerror("错误", f"创建主应用失败：{str(e)}")
        
        test_button = ttk.Button(root, text="测试主应用", command=test_main_app)
        test_button.pack(pady=10)
        
        # 关闭按钮
        close_button = ttk.Button(root, text="关闭", command=root.destroy)
        close_button.pack(pady=5)
        
    except ImportError as e:
        messagebox.showerror("导入错误", f"无法导入主应用模块：{str(e)}")
        root.destroy()
        return
    
    # 运行测试窗口
    root.mainloop()

if __name__ == "__main__":
    test_shortcut_functionality()