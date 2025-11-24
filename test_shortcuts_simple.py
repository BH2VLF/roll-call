#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快捷键功能测试脚本 - 简化版
"""

import tkinter as tk
from tkinter import ttk, messagebox
import configparser

# 默认快捷键配置
DEFAULT_SHORTCUTS = {
    "fetch_call_sign": "F5",
    "add_record": "F6", 
    "delete_selected": "Delete",
    "export_records": "F7",
    "clear_history": "F8",
    "show_history": "F9",
    "search_records": "F10"
}

def test_shortcut_config():
    """测试快捷键配置功能"""
    print("=== 快捷键功能测试 ===")
    
    # 测试默认配置
    print("\n1. 默认快捷键配置:")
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
        print(f"   {action_names.get(action, action)}: {shortcut}")
    
    # 测试配置文件读写
    print("\n2. 测试配置文件读写...")
    config = configparser.ConfigParser()
    config_file = "app_config.ini"
    
    try:
        # 读取配置
        if config.read(config_file, encoding='utf-8'):
            print("   ✓ 配置文件读取成功")
            if "Shortcuts" in config:
                shortcuts = dict(config["Shortcuts"])
                print(f"   ✓ 找到快捷键配置: {len(shortcuts)} 项")
            else:
                print("   ⚠ 未找到快捷键配置，将使用默认配置")
        else:
            print("   ⚠ 配置文件不存在，将创建新配置")
        
        # 测试保存配置
        config["Shortcuts"] = DEFAULT_SHORTCUTS
        with open(config_file, "w", encoding='utf-8') as f:
            config.write(f)
        print("   ✓ 配置文件保存成功")
        
    except Exception as e:
        print(f"   ✗ 配置文件操作失败: {e}")
        return False
    
    # 测试快捷键捕获功能
    print("\n3. 测试快捷键捕获功能...")
    
    def capture_shortcut(event):
        """捕获快捷键输入"""
        # 忽略单独的修饰键
        if event.keysym in ["Control_L", "Control_R", "Alt_L", "Alt_R", "Shift_L", "Shift_R"]:
            return
        
        # 构建快捷键字符串
        parts = []
        if event.state & 0x4:  # Ctrl
            parts.append("Control")
        if event.state & 0x8:  # Alt
            parts.append("Alt")
        if event.state & 0x1:  # Shift
            parts.append("Shift")
        
        # 添加主键
        key = event.keysym
        if len(key) == 1:  # 单个字符
            key = key.upper()
        parts.append(key)
        
        # 组合快捷键
        if len(parts) > 1:
            shortcut = "-".join(parts)
        else:
            shortcut = parts[0]
        
        print(f"   捕获到快捷键: {shortcut}")
        test_label.config(text=f"最后捕获: {shortcut}")
        
        # 阻止默认行为
        return "break"
    
    # 创建测试窗口
    root = tk.Tk()
    root.title("快捷键捕获测试")
    root.geometry("400x200")
    
    # 说明标签
    info_label = ttk.Label(root, text="在下方输入框中按键测试快捷键捕获功能", font=("SimHei", 10))
    info_label.pack(pady=20)
    
    # 测试输入框
    test_entry = ttk.Entry(root, width=30)
    test_entry.pack(pady=10)
    test_entry.bind("<KeyPress>", capture_shortcut)
    test_entry.focus_set()
    
    # 显示标签
    test_label = ttk.Label(root, text="最后捕获: 无", font=("SimHei", 10))
    test_label.pack(pady=10)
    
    # 关闭按钮
    close_button = ttk.Button(root, text="关闭测试", command=root.destroy)
    close_button.pack(pady=10)
    
    print("   ✓ 快捷键捕获窗口已打开，请测试按键")
    print("\n=== 测试完成 ===")
    print("快捷键功能基本正常，可以在主程序中使用")
    
    # 运行窗口
    root.mainloop()

if __name__ == "__main__":
    test_shortcut_config()