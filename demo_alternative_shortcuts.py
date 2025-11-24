#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
备选框快捷键功能演示脚本
展示备选框快捷键的使用方法和效果
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time

class AlternativeShortcutsDemo:
    def __init__(self, root):
        self.root = root
        self.root.title("备选框快捷键功能演示")
        self.root.geometry("700x500")
        
        # 创建主框架
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="备选框快捷键功能演示", font=("SimHei", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # 说明框架
        info_frame = ttk.LabelFrame(main_frame, text="功能说明", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 20))
        
        info_text = """
1. 备选框用于存储从PI-STAR盒子抓取的呼号
2. 按数字键 1-5 可以快速选择对应备选框中的呼号
3. 选中的呼号会自动填充到主呼号输入框中
4. 支持自定义快捷键（通过设置菜单）
        """
        
        info_label = ttk.Label(info_frame, text=info_text.strip(), font=("SimHei", 10), justify=tk.LEFT)
        info_label.pack(anchor=tk.W)
        
        # 备选框框架
        alt_frame = ttk.LabelFrame(main_frame, text="备选框（按数字键1-5选择）", padding="10")
        alt_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 创建5个备选框
        self.alternative_entries = []
        for i in range(5):
            ttk.Label(alt_frame, text=f"备选框{i+1}:").grid(row=0, column=i*2, padx=5, pady=5, sticky=tk.W)
            entry = ttk.Entry(alt_frame, width=12, font=("SimHei", 10))
            entry.grid(row=0, column=i*2+1, padx=5, pady=5)
            self.alternative_entries.append(entry)
        
        # 填充示例呼号
        sample_calls = ["BH2VLF", "BG8VIP", "BD8ABC", "BA8XYZ", "BG8TEST"]
        for i, call in enumerate(sample_calls):
            self.alternative_entries[i].insert(0, call)
        
        # 主呼号输入框
        main_frame2 = ttk.LabelFrame(main_frame, text="主呼号输入框（快捷键目标）", padding="10")
        main_frame2.pack(fill=tk.X, pady=(0, 20))
        
        self.call_sign_var = tk.StringVar()
        self.call_sign_entry = ttk.Entry(main_frame2, textvariable=self.call_sign_var, width=25, font=("SimHei", 12, "bold"))
        self.call_sign_entry.pack(pady=5)
        
        # 状态显示
        status_frame = ttk.LabelFrame(main_frame, text="操作状态", padding="10")
        status_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.status_var = tk.StringVar(value="准备就绪，按数字键 1-5 测试快捷键功能")
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, font=("SimHei", 10), foreground="blue")
        self.status_label.pack(anchor=tk.W)
        
        # 操作历史
        history_frame = ttk.LabelFrame(main_frame, text="操作历史", padding="10")
        history_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建操作历史文本框
        self.history_text = tk.Text(history_frame, height=8, font=("SimHei", 9))
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_text.yview)
        self.history_text.configure(yscrollcommand=scrollbar.set)
        
        self.history_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定快捷键
        self.bind_shortcuts()
        
        # 添加初始提示
        self.add_history("系统启动", "备选框快捷键演示已准备就绪")
        self.add_history("提示", "按数字键 1-5 测试快捷键功能")
    
    def bind_shortcuts(self):
        """绑定备选框快捷键"""
        for i in range(5):
            self.root.bind(f"<{i+1}>", lambda e, idx=i: self.trigger_alternative_entry(idx))
    
    def trigger_alternative_entry(self, index):
        """触发备选框快捷键功能"""
        try:
            if 0 <= index < len(self.alternative_entries):
                call_sign = self.alternative_entries[index].get().strip()
                if call_sign:
                    # 填充到主呼号输入框
                    self.call_sign_var.set(call_sign)
                    
                    # 更新状态
                    self.status_var.set(f"快捷键触发：备选框{index + 1} -> {call_sign}")
                    
                    # 设置焦点并选中文本
                    self.call_sign_entry.focus()
                    self.call_sign_entry.selection_range(0, tk.END)
                    
                    # 添加历史记录
                    self.add_history(f"快捷键 {index+1}", f"选择备选框{index + 1}中的呼号：{call_sign}")
                    
                    # 高亮显示对应的备选框
                    self.highlight_alternative_entry(index)
                else:
                    self.status_var.set(f"备选框{index + 1} 为空，无法选择")
                    self.add_history(f"快捷键 {index+1}", f"备选框{index + 1} 为空")
            else:
                self.status_var.set(f"备选框{index + 1} 不存在")
        except Exception as e:
            self.status_var.set(f"触发备选框快捷键失败: {e}")
            self.add_history("错误", f"触发备选框快捷键失败: {e}")
    
    def highlight_alternative_entry(self, index):
        """高亮显示对应的备选框"""
        # 重置所有备选框背景色
        for entry in self.alternative_entries:
            entry.configure(background="white")
        
        # 高亮选中的备选框
        if 0 <= index < len(self.alternative_entries):
            self.alternative_entries[index].configure(background="#90EE90")  # 浅绿色
            
            # 1秒后恢复原色
            self.root.after(1000, lambda: self.alternative_entries[index].configure(background="white"))
    
    def add_history(self, action, description):
        """添加操作历史记录"""
        timestamp = time.strftime("%H:%M:%S")
        history_entry = f"[{timestamp}] {action}: {description}\n"
        
        self.history_text.insert(tk.END, history_entry)
        self.history_text.see(tk.END)  # 自动滚动到最新记录
        
        # 限制历史记录行数
        lines = self.history_text.get("1.0", tk.END).split('\n')
        if len(lines) > 50:  # 保留最近50条记录
            self.history_text.delete("1.0", "2.0")

def main():
    """主函数"""
    root = tk.Tk()
    app = AlternativeShortcutsDemo(root)
    
    # 居中显示窗口
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f"{width}x{height}+{x}+{y}")
    
    # 运行主循环
    root.mainloop()

if __name__ == "__main__":
    main()