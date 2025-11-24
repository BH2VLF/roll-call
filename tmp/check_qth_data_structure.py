#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查看call_sign_history.db数据库中qth_data表的结构和数据
"""

import sqlite3
import os

def check_qth_data_structure():
    """检查qth_data表的结构和数据"""
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'call_sign_history.db')
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='qth_data'")
        table_exists = cursor.fetchone()
        
        if not table_exists:
            print("❌ qth_data表不存在")
            return
        
        print("✅ qth_data表存在")
        
        # 获取表结构
        cursor.execute("PRAGMA table_info(qth_data)")
        columns = cursor.fetchall()
        
        print("\n📋 表结构:")
        print("-" * 50)
        for col in columns:
            print(f"列名: {col[1]}, 类型: {col[2]}, 非空: {'是' if col[3] else '否'}, 默认值: {col[4]}, 主键: {'是' if col[5] else '否'}")
        
        # 获取数据总数
        cursor.execute("SELECT COUNT(*) FROM qth_data")
        total_count = cursor.fetchone()[0]
        print(f"\n📊 数据总数: {total_count}")
        
        # 获取省份数量
        cursor.execute("SELECT COUNT(DISTINCT 省) FROM qth_data")
        province_count = cursor.fetchone()[0]
        print(f"省份数量: {province_count}")
        
        # 获取城市数量
        cursor.execute("SELECT COUNT(DISTINCT 市) FROM qth_data")
        city_count = cursor.fetchone()[0]
        print(f"城市数量: {city_count}")
        
        # 获取区县数量
        cursor.execute("SELECT COUNT(DISTINCT 区) FROM qth_data")
        district_count = cursor.fetchone()[0]
        print(f"区县数量: {district_count}")
        
        # 显示前10条数据示例
        print("\n📝 数据示例 (前10条):")
        print("-" * 80)
        cursor.execute("SELECT * FROM qth_data LIMIT 10")
        rows = cursor.fetchall()
        
        # 获取列名
        column_names = [description[0] for description in cursor.description]
        print(" | ".join(column_names))
        print("-" * 80)
        
        for row in rows:
            print(" | ".join(str(cell) if cell is not None else "NULL" for cell in row))
        
        # 检查是否有首字母列
        if '首字母' in [col[1] for col in columns]:
            print("\n🔤 首字母数据示例:")
            print("-" * 50)
            cursor.execute("SELECT DISTINCT 省, 市, 首字母 FROM qth_data WHERE 首字母 IS NOT NULL LIMIT 10")
            pinyin_rows = cursor.fetchall()
            for row in pinyin_rows:
                print(f"省: {row[0]}, 市: {row[1]}, 首字母: {row[2]}")
        
        # 检查特定省份的数据
        print("\n🏙️ 各省份城市数量:")
        print("-" * 50)
        cursor.execute("SELECT 省, COUNT(DISTINCT 市) as 城市数量 FROM qth_data GROUP BY 省 ORDER BY 城市数量 DESC LIMIT 10")
        province_city_counts = cursor.fetchall()
        for row in province_city_counts:
            print(f"{row[0]}: {row[1]}个城市")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 检查数据库时发生错误: {str(e)}")

if __name__ == "__main__":
    check_qth_data_structure()