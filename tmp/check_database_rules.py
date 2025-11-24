import os
import sys
import sqlite3

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def check_database_rules():
    """检查数据库中的呼号规则，特别是针对测试失败的代码"""
    # 连接数据库
    db_path = 'call_sign_history.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"连接到数据库: {db_path}")
        print("=" * 60)
        
        # 检查测试中失败的代码
        test_codes = ['2', '2V', 'BV', 'VS', 'XX', 'BA', 'BD', 'BG', 'BH']
        
        print("检查数据库中的呼号规则:")
        for code in test_codes:
            # 查询代码对应的省份
            cursor.execute(
                'SELECT prefix, district, description FROM chinese_call_sign_rules WHERE prefix = ?',
                (code,)
            )
            result = cursor.fetchone()
            
            if result:
                print(f"代码: {code:<4} 省份: {result[1]:<15} 描述: {result[2]}")
            else:
                print(f"代码: {code:<4} 未找到匹配的规则")
        
        print("=" * 60)
        
        # 查看所有两位前缀的规则，因为我们的逻辑可能需要这些
        print("查看所有两位前缀的规则:")
        cursor.execute(
            'SELECT prefix, district, description FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 2'
        )
        results = cursor.fetchall()
        
        for result in results:
            print(f"代码: {result[0]:<4} 省份: {result[1]:<15} 描述: {result[2]}")
        
        print("=" * 60)
        
        # 查看所有一位数字前缀的规则
        print("查看所有一位数字前缀的规则:")
        cursor.execute(
            'SELECT prefix, district, description FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix BETWEEN "0" AND "9"'
        )
        results = cursor.fetchall()
        
        for result in results:
            print(f"代码: {result[0]:<4} 省份: {result[1]:<15} 描述: {result[2]}")
        
        print("=" * 60)
        
        # 查看所有一位字母前缀的规则
        print("查看所有一位字母前缀的规则:")
        cursor.execute(
            "SELECT prefix, district, description FROM chinese_call_sign_rules WHERE LENGTH(prefix) = 1 AND prefix BETWEEN 'A' AND 'Z'"
        )
        results = cursor.fetchall()
        
        for result in results:
            print(f"代码: {result[0]:<4} 省份: {result[1]:<15} 描述: {result[2]}")
        
        conn.close()
        
    except sqlite3.Error as e:
        print(f"查询数据库时发生错误: {str(e)}")


if __name__ == "__main__":
    check_database_rules()