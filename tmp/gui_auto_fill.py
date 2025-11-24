import pyautogui
import time
import random
import sqlite3

def auto_fill_gui():
    """自动向运行中的点名软件GUI填充测试数据"""
    
    print("=== 点名软件GUI自动填充测试 ===")
    print("正在准备自动填充...")
    
    # 连接数据库获取呼号
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    
    # 获取10个呼号用于测试
    cursor.execute('SELECT call_sign FROM call_sign_library LIMIT 10')
    call_signs = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    print(f"获取到 {len(call_signs)} 个呼号用于测试")
    print("呼号列表:", call_signs)
    
    # 等待用户准备好
    print("\n请确保点名软件窗口处于活动状态...")
    print("5秒后开始自动填充...")
    time.sleep(5)
    
    # 模拟键盘快捷键激活窗口
    pyautogui.hotkey('alt', 'tab')
    time.sleep(1)
    
    # 测试呼号重复检查
    print("\n1. 测试呼号重复检查...")
    test_call_sign = call_signs[0]
    
    # 第一次添加呼号
    print(f"   - 添加呼号: {test_call_sign}")
    pyautogui.write(test_call_sign)
    pyautogui.press('tab')
    pyautogui.write('北京')
    pyautogui.press('tab')
    pyautogui.write('IC-7300')
    pyautogui.press('tab')
    pyautogui.write('100W')
    pyautogui.press('tab')
    pyautogui.write('DP天线')
    pyautogui.press('tab')
    pyautogui.write('1')  # 接入方式1-热点盒子
    pyautogui.press('enter')  # 确认添加
    time.sleep(2)
    
    # 第二次尝试添加相同呼号
    print(f"   - 再次添加相同呼号: {test_call_sign} (应该显示错误)")
    pyautogui.write(test_call_sign)
    pyautogui.press('tab')
    pyautogui.write('北京')
    pyautogui.press('tab')
    pyautogui.write('IC-7300')
    pyautogui.press('tab')
    pyautogui.write('100W')
    pyautogui.press('tab')
    pyautogui.write('DP天线')
    pyautogui.press('tab')
    pyautogui.write('1')
    pyautogui.press('enter')
    time.sleep(3)
    
    # 处理可能的错误对话框
    pyautogui.press('enter')  # 确认错误对话框
    
    # 清空输入框，准备下一个
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.press('backspace')
    
    # 添加多个呼号测试滚动功能
    print("\n2. 测试滚动功能...")
    print("   - 添加多个呼号，观察滚动是否锁定在主控行")
    
    for i, call_sign in enumerate(call_signs[1:6]):  # 添加5个呼号
        print(f"   - 添加呼号 {i+2}: {call_sign}")
        pyautogui.write(call_sign)
        pyautogui.press('tab')
        pyautogui.write(f'地点{i+1}')
        pyautogui.press('tab')
        pyautogui.write(f'设备{i+1}')
        pyautogui.press('tab')
        pyautogui.write(f'{random.randint(10, 100)}W')
        pyautogui.press('tab')
        pyautogui.write(f'天线{i+1}')
        pyautogui.press('tab')
        pyautogui.write(str(random.randint(1, 2)))  # 随机选择接入方式
        pyautogui.press('enter')
        time.sleep(1)
        
        # 清空输入框
        pyautogui.hotkey('ctrl', 'a')
        pyautogui.press('backspace')
    
    print("\n3. 测试完成！")
    print("请手动验证以下功能:")
    print("   - 呼号重复检查是否正常工作")
    print("   - 滚动是否锁定在主控行附近")
    print("   - 确认时间格式是否为 HH:MM")
    print("   - 接入方式显示是否正确")

if __name__ == "__main__":
    try:
        auto_fill_gui()
    except Exception as e:
        print(f"自动填充出错: {e}")
        print("请手动进行测试")