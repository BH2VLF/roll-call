import os
import sys
import sqlite3
from call_sign_province_mapper import call_sign_province_mapper
from chinese_call_sign_database import ChineseCallSignDatabase

# 确保中文正常显示
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_chinese_call_sign_database():
    """测试中国呼号识别库数据库功能"""
    print("===== 测试中国呼号识别库数据库功能 =====")
    
    # 检查数据库文件是否存在
    db_path = 'call_sign_history.db'
    print(f"检查数据库文件 '{db_path}' 是否存在: {os.path.exists(db_path)}")
    
    # 创建数据库实例
    try:
        db = ChineseCallSignDatabase()
        print("数据库实例创建成功")
        
        # 测试获取所有规则
        rules = db.get_all_rules()
        print(f"数据库中共包含 {len(rules)} 条呼号规则")
        
        # 打印前5条规则
        print("前5条呼号规则:")
        for i, rule in enumerate(rules[:5]):
            print(f"  {i+1}. 前缀: {rule['prefix']}, 地区: {rule['district']}, 类型: {rule['call_sign_type']}")
            
        # 测试添加新规则
        new_prefix = 'BX'
        success = db.add_call_sign_rule(new_prefix, '测试地区', '测试区域', '测试类型', '测试描述')
        print(f"添加新规则 '{new_prefix}': {'成功' if success else '失败'}")
        
        # 测试获取特定规则
        new_rule = db.get_call_sign_info(f'{new_prefix}123')
        if new_rule:
            print(f"获取规则 '{new_prefix}': 地区={new_rule['district']}, 类型={new_rule['call_sign_type']}")
        else:
            print(f"未能获取规则 '{new_prefix}'")
            
        # 测试更新规则
        success = db.update_call_sign_rule(new_prefix, district='更新后的测试地区')
        print(f"更新规则 '{new_prefix}': {'成功' if success else '失败'}")
        
        # 再次获取规则验证更新
        updated_rule = db.get_call_sign_info(f'{new_prefix}123')
        if updated_rule:
            print(f"更新后规则 '{new_prefix}': 地区={updated_rule['district']}")
        
        # 测试删除规则
        success = db.delete_call_sign_rule(new_prefix)
        print(f"删除规则 '{new_prefix}': {'成功' if success else '失败'}")
        
    except Exception as e:
        print(f"数据库测试失败: {str(e)}")
    
    print()

def test_call_sign_recognition():
    """测试呼号识别功能"""
    print("===== 测试呼号识别功能 =====")
    
    # 测试用的呼号列表
    test_calls = [
        'BH2VLF',   # 应该识别为河北省
        'BA1AA',    # 应该识别为北京市
        'BD2AA',    # 应该识别为河北省
        'BG3AA',    # 应该识别为内蒙古自治区
        'BI4AA',    # 应该识别为山西省
        'BD5AA',    # 应该识别为山东省
        'BH6AA',    # 应该识别为河南省
        'BA7AA',    # 应该识别为辽宁省
        'BH8AA',    # 应该识别为吉林省
        'BI9AA',    # 应该识别为黑龙江省
        'BD0AA',    # 应该识别为澳门特别行政区
        'BDAAA',    # 应该识别为江苏省
        'BDBAA',    # 应该识别为浙江省
        'BDCAA',    # 应该识别为安徽省
        'BDDAA',    # 应该识别为福建省
        'BDIAA',    # 应该识别为广西壮族自治区
        'BDKAA',    # 应该识别为四川省
        'BDPAA',    # 应该识别为甘肃省
        'BDSAA',    # 应该识别为新疆维吾尔自治区
        'BDUAA',    # 应该识别为香港特别行政区
        'K1ABC',    # 不是中国呼号，应该返回空
        'ABC',      # 长度不足，应该返回空
        ''          # 空字符串，应该返回空
    ]
    
    # 测试识别结果
    print(f"共测试 {len(test_calls)} 个呼号:")
    success_count = 0
    failed_count = 0
    
    for call in test_calls:
        # 记录开始时间
        import time
        start_time = time.time()
        
        # 调用识别函数
        province = call_sign_province_mapper.recognize_province(call)
        
        # 计算耗时
        elapsed_time = (time.time() - start_time) * 1000  # 转换为毫秒
        
        # 判断是否成功识别
        # 对于非中国呼号、长度不足或空字符串，应该返回空
        if (call and len(call) >= 3 and call[0].upper() == 'B'):
            if province:
                success_count += 1
                print(f"呼号: {call:<8} -> 省份: {province:<12} [成功] ({elapsed_time:.2f}ms)")
            else:
                failed_count += 1
                print(f"呼号: {call:<8} -> 省份: 未识别        [失败] ({elapsed_time:.2f}ms)")
        else:
            if not province:
                success_count += 1
                print(f"呼号: {call!r:<8} -> 省份: 空          [正确] ({elapsed_time:.2f}ms)")
            else:
                failed_count += 1
                print(f"呼号: {call!r:<8} -> 省份: {province:<12} [错误] ({elapsed_time:.2f}ms)")
    
    print(f"识别结果: 成功 {success_count} 个, 失败 {failed_count} 个")
    accuracy = (success_count / len(test_calls)) * 100 if test_calls else 0
    print(f"识别准确率: {accuracy:.2f}%")
    print()

def check_database_integration():
    """检查数据库集成是否正常工作"""
    print("===== 检查数据库集成 =====")
    
    # 检查call_sign_province_mapper是否能够正确使用数据库
    db_instance = call_sign_province_mapper.get_db_instance()
    if db_instance and db_instance != False:
        print("数据库集成成功")
        
        # 检查数据库连接状态
        try:
            # 测试连接到主数据库
            conn = sqlite3.connect('call_sign_history.db')
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM chinese_call_sign_rules')
            count = cursor.fetchone()[0]
            conn.close()
            print(f"数据库中包含 {count} 条呼号规则")
        except Exception as e:
            print(f"数据库连接测试失败: {str(e)}")
    else:
        print("数据库集成失败")
    print()

if __name__ == '__main__':
    # 运行所有测试
    print("开始中国呼号识别库测试...\n")
    
    # 测试数据库功能
    test_chinese_call_sign_database()
    
    # 测试呼号识别
    test_call_sign_recognition()
    
    # 检查数据库集成
    check_database_integration()
    
    print("测试完成!")
    
    # 如果测试失败，提示用户
    # （这里可以根据实际测试结果添加相应的错误处理逻辑）