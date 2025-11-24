import sqlite3

# 连接到数据库
def check_call_sign_mapping(call_sign):
    """检查指定呼号在数据库中的映射规则"""
    try:
        conn = sqlite3.connect('call_sign_history.db')
        cursor = conn.cursor()
        
        print(f"检查呼号 '{call_sign}' 的映射规则...")
        print("=" * 50)
        
        # 先检查表结构
        print("检查chinese_call_sign_rules表结构:")
        cursor.execute('PRAGMA table_info(chinese_call_sign_rules)')
        columns = cursor.fetchall()
        for column in columns:
            print(f"列: {column[1]}, 类型: {column[2]}")
        
        print("\n" + "=" * 50)
        
        # 打印数据库中的所有规则（使用简单查询，避免列名错误）
        print("数据库中所有的呼号规则:")
        cursor.execute('SELECT * FROM chinese_call_sign_rules ORDER BY prefix')
        all_rules = cursor.fetchall()
        
        if not all_rules:
            print("数据库中没有呼号规则。")
        else:
            # 获取列名
            column_names = [desc[0] for desc in cursor.description]
            print(f"列名: {column_names}")
            
            for rule in all_rules:
                rule_dict = dict(zip(column_names, rule))
                prefix = rule_dict.get('prefix', '')
                district = rule_dict.get('district', '')
                print(f"前缀: {prefix}, 地区: {district}")
        
        print("\n" + "=" * 50)
        
        # 模拟call_sign_province_mapper.recognize_province的匹配过程
        print(f"\n模拟识别呼号 '{call_sign}' 的省份过程:")
        
        # 转换为大写
        call_sign = call_sign.upper()
        print(f"处理后的呼号: {call_sign}")
        
        # 1. 首先尝试通过第1-2位匹配
        if len(call_sign) >= 2:
            first_two_chars = call_sign[:2]
            print(f"1. 尝试匹配前两位字符 '{first_two_chars}'...")
            cursor.execute(
                'SELECT district FROM chinese_call_sign_rules WHERE prefix = ?',
                (first_two_chars,)
            )
            result = cursor.fetchone()
            if result:
                print(f"   匹配成功! 省份: {result[0]}")
            else:
                print(f"   未匹配到规则")
        
        # 2. 对于B开头的呼号，尝试通过第3位匹配北京
        if call_sign.startswith('B') and len(call_sign) >= 3:
            third_char = call_sign[2]
            print(f"2. 尝试匹配B开头呼号的第3位字符 '{third_char}'...")
            if third_char == '1':
                print(f"   匹配北京规则! 省份: 北京市")
            else:
                print(f"   不是北京规则")
        
        # 3. 尝试通过第3-4位匹配
        if len(call_sign) >= 4:
            region_code = call_sign[2:4]
            print(f"3. 尝试匹配第3-4位字符 '{region_code}'...")
            cursor.execute(
                'SELECT district FROM chinese_call_sign_rules WHERE prefix = ?',
                (region_code,)
            )
            result = cursor.fetchone()
            if result:
                print(f"   匹配成功! 省份: {result[0]}")
            else:
                print(f"   未匹配到规则")
        
        # 4. 尝试使用第3位单个字符进行匹配
        if call_sign.startswith('B') and len(call_sign) >= 3:
            third_char = call_sign[2]
            print(f"4. 尝试匹配第3位单个字符 '{third_char}'...")
            cursor.execute(
                'SELECT district FROM chinese_call_sign_rules WHERE prefix = ?',
                (third_char,)
            )
            result = cursor.fetchone()
            if result:
                print(f"   匹配成功! 省份: {result[0]}")
            else:
                print(f"   未匹配到规则")
                print(f"最终识别结果: 未知省份")
        
        # 检查BH相关的特殊规则
        print(f"\n" + "=" * 50)
        print("检查BH相关的特殊规则:")
        cursor.execute(
            'SELECT prefix, district FROM chinese_call_sign_rules WHERE prefix LIKE ?',
            ('BH%',)
        )
        bh_rules = cursor.fetchall()
        if bh_rules:
            for rule in bh_rules:
                print(f"前缀: {rule[0]}, 地区: {rule[1]}")
        else:
            print("没有找到BH相关的规则。")
        
        # 检查数据库中是否存在BH2VLF的记录
        print(f"\n" + "=" * 50)
        print("检查BH2VLF在call_sign_library表中的记录:")
        try:
            cursor.execute(
                'SELECT * FROM call_sign_library WHERE call_sign = ?',
                ('BH2VLF',)
            )
            library_result = cursor.fetchone()
            if library_result:
                # 获取列名
                column_names = [desc[0] for desc in cursor.description]
                lib_dict = dict(zip(column_names, library_result))
                province = lib_dict.get('province', '')
                qth = lib_dict.get('qth', '')
                print(f"在call_sign_library中找到记录: 省份={province}, QTH={qth}")
            else:
                print("在call_sign_library中未找到记录。")
        except sqlite3.Error as e:
            print(f"查询call_sign_library表时出错: {str(e)}")
            
        print(f"\n" + "=" * 50)
        print("检查BH2VLF在call_signs历史表中的记录:")
        try:
            cursor.execute(
                'SELECT * FROM call_signs WHERE call_sign = ?',
                ('BH2VLF',)
            )
            history_result = cursor.fetchone()
            if history_result:
                # 获取列名
                column_names = [desc[0] for desc in cursor.description]
                hist_dict = dict(zip(column_names, history_result))
                province = hist_dict.get('province', '')
                qth = hist_dict.get('qth', '')
                print(f"在call_signs历史表中找到记录: 省份={province}, QTH={qth}")
            else:
                print("在call_signs历史表中未找到记录。")
        except sqlite3.Error as e:
            print(f"查询call_signs表时出错: {str(e)}")
            
    except Exception as e:
        print(f"查询过程中发生错误: {str(e)}")
    finally:
        if 'conn' in locals() and conn:
            conn.close()

# 执行查询
if __name__ == '__main__':
    check_call_sign_mapping('BH2VLF')