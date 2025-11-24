#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
备选框快捷键功能测试脚本
测试备选框快捷键的配置和功能
"""

import tkinter as tk
from tkinter import ttk, messagebox
import configparser
import os

# 模拟默认快捷键配置
DEFAULT_SHORTCUTS = {
    "fetch_call_sign": "F5",
    "add_record": "F6", 
    "delete_selected": "Delete",
    "export_records": "F7",
    "clear_history": "F8",
    "show_history": "F9",
    "search_records": "F10",
    "alternative_1": "1",
    "alternative_2": "2",
    "alternative_3": "3",
    "alternative_4": "4",
    "alternative_5": "5"
}

def load_shortcut_config():
    """加载快捷键配置（模拟主程序方法）"""
    try:
        config = configparser.ConfigParser()
        config_file = "app_config.ini"
        
        if os.path.exists(config_file):
            config.read(config_file, encoding='utf-8')
            if "Shortcuts" in config:
                return dict(config["Shortcuts"])
            else:
                return DEFAULT_SHORTCUTS.copy()
        else:
            return DEFAULT_SHORTCUTS.copy()
    except Exception as e:
        print(f"   ⚠ 加载快捷键配置失败: {e}")
        return DEFAULT_SHORTCUTS.copy()

def test_alternative_shortcuts():
    """测试备选框快捷键配置"""
    print("=== 备选框快捷键功能测试 ===\n")
    
    try:
        # 测试配置加载
        print("1. 测试备选框快捷键配置加载...")
        shortcuts = load_shortcut_config()
        
        # 检查备选框快捷键是否存在
        alternative_shortcuts = {}
        for i in range(1, 6):
            key = f"alternative_{i}"
            if key in shortcuts:
                alternative_shortcuts[key] = shortcuts[key]
            else:
                alternative_shortcuts[key] = DEFAULT_SHORTCUTS[key]
        
        print(f"   ✓ 备选框快捷键配置加载成功:")
        for key, shortcut in alternative_shortcuts.items():
            print(f"     {key}: {shortcut}")
        
        # 测试快捷键绑定逻辑
        print("\n2. 测试备选框快捷键绑定逻辑...")
        
        # 模拟绑定测试
        bindings = {}
        for action, shortcut in alternative_shortcuts.items():
            if shortcut:
                # 模拟绑定过程
                index = int(action.split("_")[1]) - 1
                bindings[f"<{shortcut}>"] = f"trigger_alternative_entry({index})"
                print(f"   ✓ 绑定快捷键 {shortcut} -> 备选框{index + 1}")
        
        print(f"   ✓ 共绑定了 {len(bindings)} 个备选框快捷键")
        
        # 创建测试界面
        print("\n3. 创建备选框快捷键测试界面...")
        create_test_interface(alternative_shortcuts)
        
        return True
        
    except Exception as e:
        print(f"   ✗ 测试失败: {e}")
        return False

def create_test_interface(alternative_shortcuts):
    """创建备选框快捷键测试界面"""
    root = tk.Tk()
    root.title("备选框快捷键功能测试")
    root.geometry("600x400")
    
    # 创建主框架
    main_frame = ttk.Frame(root, padding="20")
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # 标题
    title_label = ttk.Label(main_frame, text="备选框快捷键测试", font=("SimHei", 14, "bold"))
    title_label.pack(pady=(0, 20))
    
    # 说明
    info_label = ttk.Label(main_frame, text="按数字键 1-5 测试备选框快捷键功能", font=("SimHei", 10))
    info_label.pack(pady=(0, 20))
    
    # 创建备选框框架
    alt_frame = ttk.LabelFrame(main_frame, text="备选框", padding="10")
    alt_frame.pack(fill=tk.X, pady=10)
    
    # 创建5个备选框
    alternative_entries = []
    for i in range(5):
        ttk.Label(alt_frame, text=f"备选框{i+1}:").grid(row=0, column=i*2, padx=5, pady=5, sticky=tk.W)
        entry = ttk.Entry(alt_frame, width=10)
        entry.grid(row=0, column=i*2+1, padx=5, pady=5)
        alternative_entries.append(entry)
        
        # 填充测试数据
        test_calls = ["BH2VLF", "BG8VIP", "BD8ABC", "BA8XYZ", "BG8TEST"]
        if i < len(test_calls):
            entry.insert(0, test_calls[i])
    
    # 主呼号输入框
    main_frame2 = ttk.LabelFrame(main_frame, text="主呼号输入框", padding="10")
    main_frame2.pack(fill=tk.X, pady=10)
    
    call_sign_var = tk.StringVar()
    call_sign_entry = ttk.Entry(main_frame2, textvariable=call_sign_var, width=20, font=("SimHei", 12))
    call_sign_entry.pack(pady=5)
    
    # 状态显示
    status_var = tk.StringVar(value="准备就绪，按数字键 1-5 测试快捷键")
    status_label = ttk.Label(main_frame, textvariable=status_var, font=("SimHei", 10))
    status_label.pack(pady=10)
    
    def trigger_alternative_entry(index):
        """触发备选框快捷键功能"""
        try:
            if 0 <= index < len(alternative_entries):
                call_sign = alternative_entries[index].get().strip()
                if call_sign:
                    call_sign_var.set(call_sign)
                    status_var.set(f"快捷键触发：备选框{index + 1} -> {call_sign}")
                    call_sign_entry.focus()
                    call_sign_entry.selection_range(0, tk.END)
                else:
                    status_var.set(f"备选框{index + 1} 为空")
            else:
                status_var.set(f"备选框{index + 1} 不存在")
        except Exception as e:
            status_var.set(f"触发备选框快捷键失败: {e}")
    
    # 绑定快捷键
    for action, shortcut in alternative_shortcuts.items():
        if shortcut:
            index = int(action.split("_")[1]) - 1
            root.bind(f"<{shortcut}>", lambda e, idx=index: trigger_alternative_entry(idx))
    
    # 绑定关闭事件
    def on_closing():
        root.quit()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    print("   ✓ 测试界面创建完成")
    print("\n=== 测试说明 ===")
    print("1. 按数字键 1-5 触发对应备选框快捷键")
    print("2. 观察主呼号输入框是否正确填充")
    print("3. 检查状态提示信息")
    print("4. 关闭窗口结束测试")
    
    # 启动界面
    root.mainloop()

if __name__ == "__main__":
    success = test_alternative_shortcuts()
    if success:
        print("\n=== 测试完成 ===")
    else:
        print("\n=== 测试失败 ===")
        messagebox.showerror("测试失败", "备选框快捷键功能测试失败")