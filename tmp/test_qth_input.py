import sys
import os
import sqlite3

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class QTHInputTester:
    def __init__(self):
        # 初始化省份缩写映射表（与主应用保持一致）
        self.province_abbrs = {
            # 直辖市
            'bjs': '北京市',
            'bj': '北京市',
            'shs': '上海市',
            'sh': '上海市',
            'tjs': '天津市',
            'tj': '天津市',
            'cqs': '重庆市',
            'cq': '重庆市',
            # 其他省份
            'hljs': '黑龙江省',
            'hlj': '黑龙江省',
            'jls': '吉林省',
            'jl': '吉林省',
            'lns': '辽宁省',
            'ln': '辽宁省',
            'hbs': '河北省',
            'hb': '河北省',
            'sxs': '山西省',
            'sx': '山西省',
            'nms': '内蒙古自治区',
            'nm': '内蒙古自治区',
            'gs': '甘肃省',
            'gss': '甘肃省',
            'qhs': '青海省',
            'qh': '青海省',
            'nxs': '宁夏回族自治区',
            'nx': '宁夏回族自治区',
            'xjs': '新疆维吾尔自治区',
            'xj': '新疆维吾尔自治区',
            'hns': '河南省',
            'hn': '河南省',
            'sds': '山东省',
            'sd': '山东省',
            'sxs': '陕西省',
            'sx': '陕西省',
            'ahs': '安徽省',
            'ah': '安徽省',
            'jss': '江苏省',
            'js': '江苏省',
            'zjs': '浙江省',
            'zj': '浙江省',
            'fjs': '福建省',
            'fj': '福建省',
            'jxs': '江西省',
            'jx': '江西省',
            'hns': '湖南省',
            'hn': '湖南省',
            'gds': '广东省',
            'gd': '广东省',
            'gxs': '广西壮族自治区',
            'gx': '广西壮族自治区',
            'hns': '海南省',
            'hn': '海南省',
            'scs': '四川省',
            'sc': '四川省',
            'gzs': '贵州省',
            'gz': '贵州省',
            'yns': '云南省',
            'yn': '云南省',
            'tws': '台湾省',
            'tw': '台湾省',
            'xzs': '西藏自治区',
            'xz': '西藏自治区',
            'hks': '香港特别行政区',
            'hk': '香港特别行政区',
            'ams': '澳门特别行政区',
            'am': '澳门特别行政区'
        }
        
        # 定义直辖市列表
        self.municipalities = {'北京市', '上海市', '天津市', '重庆市'}
        
        # 模拟城市列表数据
        self.city_list = {
            '北京市': ['北京市'],
            '上海市': ['上海市'],
            '天津市': ['天津市'],
            '重庆市': ['重庆市'],
            '辽宁省': ['沈阳市', '大连市', '鞍山市', '抚顺市', '本溪市', '丹东市', '锦州市', '营口市', '阜新市', '辽阳市', '盘锦市', '铁岭市', '朝阳市', '葫芦岛市'],
            '黑龙江省': ['哈尔滨市', '齐齐哈尔市', '鸡西市', '鹤岗市', '双鸭山市', '大庆市', '伊春市', '佳木斯市', '七台河市', '牡丹江市', '黑河市', '绥化市', '大兴安岭地区']
        }
    
    def test_input(self, input_str):
        """测试QTH拼音输入逻辑"""
        print(f"\n测试输入: {input_str}")
        
        # 模拟未选择省和市的情况
        selected_province = None
        selected_city = None
        
        # 测试省份缩写匹配逻辑
        matched_province = None
        city_part = None
        
        # 优先检查3字母缩写
        if len(input_str) >= 3:
            for abbr in self.province_abbrs:
                if len(abbr) == 3 and input_str.startswith(abbr):
                    matched_province = self.province_abbrs[abbr]
                    city_part = input_str[3:]
                    break
            
        # 如果3字母没有匹配，检查2字母缩写
        if not matched_province and len(input_str) >= 2:
            for abbr in self.province_abbrs:
                if len(abbr) == 2 and input_str.startswith(abbr):
                    matched_province = self.province_abbrs[abbr]
                    city_part = input_str[2:]
                    break
        
        # 检查匹配结果
        if matched_province and not city_part:
            if matched_province in self.municipalities:
                print(f"✓ 匹配成功: 直接匹配直辖市 {matched_province}")
            else:
                print(f"⚠️ 提示: 非直辖市 {matched_province} 需要输入城市部分")
        elif matched_province and city_part:
            print(f"✓ 匹配成功: {matched_province} + {city_part}(城市部分)")
        else:
            # 如果没有匹配到省份缩写，检查是否为直辖市
            直辖市匹配 = False
            for abbr, province in self.province_abbrs.items():
                if province in self.municipalities and input_str in abbr:
                    print(f"✓ 匹配成功: 直辖市匹配 {province}")
                    直辖市匹配 = True
                    break
            
            if not 直辖市匹配:
                print("✗ 未匹配到任何结果: 请先输入省份缩写")
    
    def run_tests(self):
        """运行一系列测试用例"""
        print("===== QTH拼音输入测试 ======")
        print("测试目标：除直辖市外，其他省份必须先输入省再输入市")
        
        # 测试用例
        test_cases = [
            # 直辖市测试
            'bj',     # 北京市2字母缩写
            'bjs',    # 北京市3字母缩写
            'sh',     # 上海市2字母缩写
            'shs',    # 上海市3字母缩写
            'tj',     # 天津市2字母缩写
            'tjs',    # 天津市3字母缩写
            'cq',     # 重庆市2字母缩写
            'cqs',    # 重庆市3字母缩写
            
            # 非直辖市测试 - 只有省份缩写
            'hlj',    # 黑龙江省2字母缩写
            'hljs',   # 黑龙江省3字母缩写
            'ln',     # 辽宁省2字母缩写
            'lns',    # 辽宁省3字母缩写
            
            # 非直辖市测试 - 省份+城市组合
            'lnly',   # 辽宁省辽阳市
            'lnsy',   # 辽宁省沈阳市
            'hljhrb', # 黑龙江省哈尔滨市
            
            # 直接输入城市缩写（应该不匹配）
            'ly',     # 辽阳市
            'sy',     # 沈阳市
            'hrb',    # 哈尔滨市
        ]
        
        for test_case in test_cases:
            self.test_input(test_case)
        
        print("\n===== 测试完成 ======")

if __name__ == "__main__":
    tester = QTHInputTester()
    tester.run_tests()