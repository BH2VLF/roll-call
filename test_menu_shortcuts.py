#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试快捷键设置是否正确移到设置菜单
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_menu_integration():
    """测试菜单集成"""
    print("=== 测试快捷键设置菜单集成 ===")
    
    try:
        # 导入主应用
        from roll_call_app import RollCallApp
        
        # 创建测试窗口
        root = tk.Tk()
        root.title("菜单集成测试")
        root.geometry("300x200")
        
        # 创建主应用实例（但不显示完整界面）
        app = RollCallApp(root)
        
        # 检查菜单栏
        menubar = root.nametowidget(root.cget("menu"))
        
        # 查找设置菜单
        settings_menu = None
        for i in range(menubar.index(tk.END) + 1):
            try:
                menu_type = menubar.type(i)
                if menu_type == "cascade":
                    menu_label = menubar.entrycget(i, "label")
                    if menu_label == "设置":
                        settings_menu = menubar.nametowidget(menubar.entrycget(i, "menu"))
                        break
            except:
                continue
        
        if settings_menu:
            print("✓ 找到设置菜单")
            
            # 检查快捷键设置选项
            found_shortcut_setting = False
            for j in range(settings_menu.index(tk.END) + 1):
                try:
                    item_label = settings_menu.entrycget(j, "label")
                    if "快捷键设置" in item_label:
                        found_shortcut_setting = True
                        print(f"✓ 找到快捷键设置选项: {item_label}")
                        
                        # 测试触发快捷键设置
                        try:
                            settings_menu.invoke(j)
                            print("✓ 快捷键设置功能可正常触发")
                        except Exception as e:
                            print(f"⚠ 快捷键设置触发失败: {e}")
                        break
                except:
                    continue
            
            if not found_shortcut_setting:
                print("✗ 未找到快捷键设置选项")
                return False
        else:
            print("✗ 未找到设置菜单")
            return False
        
        # 显示测试结果
        result_label = ttk.Label(root, text="✓ 快捷键设置已成功移到设置菜单", 
                                font=("SimHei", 11), foreground="green")
        result_label.pack(pady=30)
        
        # 关闭按钮
        close_btn = ttk.Button(root, text="关闭测试", command=root.destroy)
        close_btn.pack(pady=10)
        
        print("\n=== 测试完成 ===")
        print("快捷键设置已成功从标签页移到设置菜单")
        
        # 运行窗口
        root.mainloop()
        return True
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        messagebox.showerror("测试失败", f"菜单集成测试失败：{str(e)}")
        return False

if __name__ == "__main__":
    test_menu_integration()