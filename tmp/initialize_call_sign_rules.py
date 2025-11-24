import sqlite3
from chinese_call_sign_database import ChineseCallSignDatabase

# 确保中文正常显示
import io
import sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def initialize_chinese_call_sign_rules():
    """初始化中国呼号规则数据库"""
    print("开始初始化中国呼号规则数据库...")
    
    # 创建数据库实例
    db = ChineseCallSignDatabase()
    
    # 清空现有规则表
    try:
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM chinese_call_sign_rules')
        conn.commit()
        conn.close()
        print("已清空现有呼号规则")
    except Exception as e:
        print(f"清空现有规则失败: {str(e)}")
    
    # 注意：原有的数字前缀规则和字母前缀规则已被移除，因为它们包含过时的映射关系
    # 如需添加新的有效规则，请在此处定义
    
    print("中国呼号规则数据库初始化完成!")

if __name__ == '__main__':
    initialize_chinese_call_sign_rules()