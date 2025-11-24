import sqlite3
import os

# 数据库文件路径
db_path = 'call_sign_history.db'

# 示例呼号列表
sample_call_signs = ['BH2VLF', 'BA1AA', 'BD2AC', 'BG3BB', 'BH4CC', 'BI5DD']

def get_province_by_call_sign(call_sign):
    """模拟系统根据呼号识别省份的过程"""
    if len(call_sign) < 4:
        return "呼号长度不足"
    
    # 提取呼号的第3-4位字符(索引从0开始)
    third_char = call_sign[2]
    third_fourth_chars = call_sign[2:4]  # 第3-4位
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 1. 首先尝试匹配2位规则(呼号的第3-4位)
        cursor.execute("""SELECT district FROM chinese_call_sign_rules WHERE prefix=?;""", (third_fourth_chars,))
        result = cursor.fetchone()
        
        if result:
            return {
                'match_type': '2位规则匹配',
                'matched_chars': third_fourth_chars,
                'province': result[0],
                'position': '呼号第3-4位'
            }
        
        # 2. 如果2位规则匹配失败，尝试匹配1位规则(呼号的第3位)
        cursor.execute("""SELECT district FROM chinese_call_sign_rules WHERE prefix=?;""", (third_char,))
        result = cursor.fetchone()
        
        if result:
            return {
                'match_type': '1位规则匹配',
                'matched_chars': third_char,
                'province': result[0],
                'position': '呼号第3位'
            }
        
        # 3. 两种规则都匹配失败
        return {
            'match_type': '未匹配',
            'matched_chars': '',
            'province': '未知',
            'position': ''
        }
        
    except Exception as e:
        return f"数据库查询错误: {str(e)}"
    finally:
        if conn:
            conn.close()

def main():
    print("呼号匹配过程演示\n")
    print("数据库表结构说明:")
    print("- 字段索引0: id (主键，自增ID)")
    print("- 字段索引1: prefix (存储呼号匹配规则，1位或2位字符)")
    print("- 字段索引2: district (存储匹配到的地区/省份)")
    print("\n匹配规则说明:")
    print("1. 2位prefix规则对应呼号的第3-4位字符")
    print("2. 1位prefix规则对应呼号的第3位字符")
    print("3. 系统优先使用2位规则进行匹配\n")
    
    # 显示示例呼号的匹配结果
    print("示例呼号匹配结果:")
    print("+----------+--------------+--------------+----------+")
    print("| 呼号     | 匹配类型     | 匹配字符     | 省份     |")
    print("+----------+--------------+--------------+----------+")
    
    for call_sign in sample_call_signs:
        result = get_province_by_call_sign(call_sign)
        
        if isinstance(result, dict):
            print(f"| {call_sign.ljust(8)} | {result['match_type'].ljust(12)} | {result['matched_chars'].ljust(12)} | {result['province'].ljust(8)} |")
        else:
            print(f"| {call_sign.ljust(8)} | {result.ljust(12)} | {' '.ljust(12)} | {' '.ljust(8)} |")
    
    print("+----------+--------------+--------------+----------+")
    
    # 显示特定规则的详细信息
    print("\n查看特定规则的详细信息:")
    
    # 查看2位规则
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n前10个2位规则及其对应关系:")
        cursor.execute("""SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix)=2 LIMIT 10;""")
        rules = cursor.fetchall()
        
        for i, (prefix, district) in enumerate(rules, 1):
            print(f"{i}. 规则 '{prefix}' (2位) 对应呼号第3-4位为'{prefix}'的呼号，归属地为{district}")
        
        # 查看1位规则
        print("\n1位规则及其对应关系:")
        cursor.execute("""SELECT prefix, district FROM chinese_call_sign_rules WHERE LENGTH(prefix)=1;""")
        rules = cursor.fetchall()
        
        for prefix, district in rules:
            print(f"规则 '{prefix}' (1位) 对应呼号第3位为'{prefix}'的呼号，归属地为{district}")
        
    except Exception as e:
        print(f"数据库查询错误: {str(e)}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    main()