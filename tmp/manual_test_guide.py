import sqlite3

def create_test_guide():
    """创建详细的手动测试指南"""
    
    print("=== 点名软件手动测试指南 ===")
    
    # 连接数据库获取呼号
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    
    # 获取测试呼号
    cursor.execute('SELECT call_sign FROM call_sign_library LIMIT 15')
    call_signs = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    print(f"测试呼号列表: {call_signs}")
    
    print("\n📋 测试步骤 (请按顺序执行):")
    
    print("\n1. ✅ 呼号重复检查测试")
    print("   - 在呼号输入框输入: 'BA1GG'")
    print("   - QTH输入: '北京'")
    print("   - 设备输入: 'IC-7300'") 
    print("   - 功率输入: '100W'")
    print("   - 天馈参数输入: 'DP天线'")
    print("   - 接入方式输入: '1'")
    print("   - 点击确认或按回车")
    print("   - 再次输入相同呼号 'BA1GG'")
    print("   - 预期结果: 显示错误提示 '呼号 BA1GG 已经存在，不能重复记录!'")
    
    print("\n2. ✅ 滚动功能测试")
    print("   - 依次添加以下呼号:")
    for i, call_sign in enumerate(call_signs[1:6]):
        print(f"     {i+1}. {call_sign}")
    print("   - 观察记录列表滚动行为")
    print("   - 预期结果: 列表锁定在主控行附近，不会滚动到最底部")
    
    print("\n3. ✅ 删除记录测试")
    print("   - 选择中间某个记录（如名次3的记录）")
    print("   - 点击'删除选中'按钮")
    print("   - 观察删除后记录顺序")
    print("   - 预期结果: 上下顺序保持不变，名次重新编号（3→2, 4→3, 5→4...）")
    
    print("\n4. ✅ 格式验证")
    print("   - 检查确认时间列: 应该显示 HH:MM 格式")
    print("   - 检查接入方式列: 应该显示 '热点盒子' 或 '数字中继'")
    print("   - 预期结果: 时间无秒数，接入方式文字正确")
    
    print("\n5. ✅ 综合测试")
    print("   - 继续添加剩余呼号")
    print("   - 测试各种边界情况")
    print("   - 验证所有功能协同工作")
    
    print("\n🔍 验证要点:")
    print("   - 每个呼号只能出现一次")
    print("   - 最新记录显示在主控行下面")
    print("   - 删除记录不会打乱顺序")
    print("   - 界面显示格式正确")
    
    print("\n🎯 测试呼号样例:")
    for i, call_sign in enumerate(call_signs):
        print(f"   {i+1}. {call_sign}")
    
    print("\n✅ 测试完成标准:")
    print("   - 所有修改功能正常工作")
    print("   - 用户体验得到改善")
    print("   - 无错误或异常行为")

if __name__ == "__main__":
    create_test_guide()