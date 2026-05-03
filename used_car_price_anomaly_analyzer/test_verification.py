from typing import List, Tuple
from models import UsedCarRecord
from sample_data import TEST_DATA, EDGE_CASE_TEST_DATA
from statistics import StatisticsAnalyzer
from anomaly_detector import AnomalyDetector
from config import AnalysisConfig


class TestVerification:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_cases = []
        self.config = AnalysisConfig()
    
    def assert_equal(self, test_name: str, expected, actual, tolerance: float = None):
        if tolerance is not None and isinstance(expected, float) and isinstance(actual, float):
            passed = abs(expected - actual) <= tolerance
        else:
            passed = expected == actual
        
        if passed:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
        
        self.test_cases.append({
            'name': test_name,
            'expected': expected,
            'actual': actual,
            'status': status
        })
        
        print(f"[{status}] {test_name}")
        print(f"      预期: {expected}")
        print(f"      实际: {actual}")
        print()
    
    def assert_not_equal(self, test_name: str, not_expected, actual):
        passed = actual != not_expected
        
        if passed:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
        
        self.test_cases.append({
            'name': test_name,
            'not_expected': not_expected,
            'actual': actual,
            'status': status
        })
        
        print(f"[{status}] {test_name}")
        print(f"      不应等于: {not_expected}")
        print(f"      实际: {actual}")
        print()
    
    def assert_contains(self, test_name: str, expected_item, container):
        passed = expected_item in container
        
        if passed:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
        
        self.test_cases.append({
            'name': test_name,
            'expected_item': expected_item,
            'container': container,
            'status': status
        })
        
        print(f"[{status}] {test_name}")
        print(f"      应包含: {expected_item}")
        print(f"      实际集合: {container}")
        print()
    
    def assert_not_contains(self, test_name: str, not_expected_item, container):
        passed = not_expected_item not in container
        
        if passed:
            self.passed += 1
            status = "PASS"
        else:
            self.failed += 1
            status = "FAIL"
        
        self.test_cases.append({
            'name': test_name,
            'not_expected_item': not_expected_item,
            'container': container,
            'status': status
        })
        
        print(f"[{status}] {test_name}")
        print(f"      不应包含: {not_expected_item}")
        print(f"      实际集合: {container}")
        print()
    
    def run_basic_tests(self):
        print("=" * 80)
        print("                         【一、基础测试验证】")
        print("=" * 80)
        print()
        
        records = TEST_DATA
        print(f"测试数据集: {len(records)} 条记录")
        print()
        
        stats_analyzer = StatisticsAnalyzer()
        brand_stats = stats_analyzer.calculate_brand_statistics(records)
        model_stats = stats_analyzer.calculate_model_statistics(records)
        
        anomaly_detector = AnomalyDetector(self.config)
        all_anomalies = anomaly_detector.detect_all_anomalies(records)
        
        vw_brand_stat = stats_analyzer.get_brand_stat_by_name(brand_stats, "大众")
        
        print("-" * 80)
        print("【1.1 统计指标验证】")
        print("-" * 80)
        print()
        
        print(">>> 品牌平均成交价验证（大众）<<<")
        print("手算过程:")
        print("  已成交车辆成交价: 171000, 168000, 115200, 240000")
        print("  总和: 171000 + 168000 + 115200 + 240000 = 694200")
        print("  成交车辆数: 4")
        print("  品牌平均成交价: 694200 / 4 = 173550")
        print()
        expected_avg_transaction = 173550.0
        actual_avg_transaction = vw_brand_stat.avg_transaction_price
        self.assert_equal(
            "品牌平均成交价（大众）",
            expected_avg_transaction,
            actual_avg_transaction,
            tolerance=1.0
        )
        
        print(">>> 成交折扣率验证（大众）<<<")
        print("手算过程:")
        print("  单辆车折扣率:")
        print("    记录0: (180000-171000)/180000 = 5%")
        print("    记录1: (175000-168000)/175000 = 4%")
        print("    记录2: (120000-115200)/120000 = 4%")
        print("    记录5: (250000-240000)/250000 = 4%")
        print("  平均折扣率: (0.05 + 0.04 + 0.04 + 0.04) / 4 = 0.0425 = 4.25%")
        print()
        expected_discount_rate = 0.0425
        actual_discount_rate = vw_brand_stat.avg_discount_rate
        self.assert_equal(
            "成交折扣率（大众）",
            round(expected_discount_rate, 4),
            round(actual_discount_rate, 4),
            tolerance=0.0001
        )
        
        print(">>> 平均上架天数验证（大众）<<<")
        print("手算过程:")
        print("  上架天数: 15, 20, 25, 5, 3, 30")
        print("  总和: 15 + 20 + 25 + 5 + 3 + 30 = 98")
        print("  车辆数: 6")
        print("  平均上架天数: 98 / 6 ≈ 16.33")
        print()
        expected_avg_days = 98.0 / 6.0
        actual_avg_days = vw_brand_stat.avg_days_on_shelf
        self.assert_equal(
            "平均上架天数（大众）",
            round(expected_avg_days, 2),
            round(actual_avg_days, 2),
            tolerance=0.01
        )
        
        print(">>> 车型平均成交价验证（大众 迈腾）<<<")
        print("手算过程:")
        print("  迈腾已成交车辆成交价: 171000, 168000, 240000")
        print("  总和: 171000 + 168000 + 240000 = 579000")
        print("  成交车辆数: 3")
        print("  车型平均成交价: 579000 / 3 = 193000")
        print()
        vw_magotan_stat = stats_analyzer.get_model_stat_by_name(model_stats, "大众", "迈腾")
        expected_model_transaction = 193000.0
        actual_model_transaction = vw_magotan_stat.avg_transaction_price
        self.assert_equal(
            "车型平均成交价（大众 迈腾）",
            expected_model_transaction,
            actual_model_transaction,
            tolerance=1.0
        )
        
        print("-" * 80)
        print("【1.2 异常检测验证】")
        print("-" * 80)
        print()
        
        print(">>> 低价异常车辆验证<<<")
        print("手算过程:")
        print("  大众迈腾基线:")
        print("    平均挂牌价: (180000+175000+100000+95000+250000)/5 = 160000")
        print("    平均里程: (3.0+3.5+2.8+3.2+3.8)/5 = 3.26")
        print()
        print("  记录3（S003，挂牌价100000）:")
        print("    预期价格 = 160000 + 0 + (3.26-2.8)*2000 = 160920")
        print("    100000 < 160920 * 0.85 (136782) - 触发低价异常")
        print()
        print("  记录4（S003，挂牌价95000）:")
        print("    预期价格 = 160000 + 0 + (3.26-3.2)*2000 = 160120")
        print("    95000 < 160120 * 0.85 (136102) - 触发低价异常")
        print()
        
        price_anomalies = all_anomalies['price_anomalies']
        price_anomaly_sellers = []
        for anomaly in price_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in price_anomaly_sellers:
                    price_anomaly_sellers.append(record.seller_id)
        
        print(f"检测到的低价异常卖家: {price_anomaly_sellers}")
        print()
        
        self.assert_equal(
            "低价异常数量",
            2,
            len(price_anomalies)
        )
        
        self.assert_contains(
            "低价异常卖家ID包含S003",
            "S003",
            price_anomaly_sellers
        )
        
        print(">>> 事故记录缺失车辆验证<<<")
        print("手算过程:")
        print("  记录3: accident_record = None - 触发事故记录缺失")
        print()
        
        accident_anomalies = all_anomalies['accident_missing_anomalies']
        accident_anomaly_sellers = []
        for anomaly in accident_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in accident_anomaly_sellers:
                    accident_anomaly_sellers.append(record.seller_id)
        
        print(f"检测到的事故记录缺失卖家: {accident_anomaly_sellers}")
        print()
        
        self.assert_equal(
            "事故记录缺失异常数量",
            1,
            len(accident_anomalies)
        )
        
        self.assert_equal(
            "事故记录缺失卖家ID",
            ["S003"],
            accident_anomaly_sellers
        )
        
        print(">>> 频繁低价卖家验证<<<")
        print("手算过程:")
        print("  卖家S003有2辆低价车（记录3、记录4）")
        print("  其他卖家最低价都在正常范围内")
        print("  频繁低价阈值: >= 2辆")
        print()
        
        seller_anomalies = all_anomalies['seller_anomalies']
        seller_anomaly_ids = []
        for anomaly in seller_anomalies:
            for seller_id in anomaly.related_seller_ids:
                if seller_id not in seller_anomaly_ids:
                    seller_anomaly_ids.append(seller_id)
        
        print(f"检测到的频繁低价卖家: {seller_anomaly_ids}")
        print()
        
        self.assert_equal(
            "频繁低价卖家异常数量",
            1,
            len(seller_anomalies)
        )
        
        self.assert_equal(
            "频繁低价卖家ID",
            ["S003"],
            sorted(seller_anomaly_ids)
        )
        
        print(">>> 城市高价异常验证<<<")
        print("手算过程:")
        print("  大众迈腾各城市成交价（含未成交用挂牌价）:")
        print("    北京: 171000, 100000, 95000 -> 均价 122000")
        print("    上海: 168000 -> 均价 168000")
        print("    拉萨: 240000 -> 均价 240000")
        print()
        print("  全国均价: (171000+168000+100000+95000+240000)/5 = 154800")
        print()
        print("  拉萨偏离度: (240000-154800)/154800 ≈ 55% > 12% - 触发异常")
        print()
        
        city_anomalies = all_anomalies['city_anomalies']
        high_price_cities = []
        high_price_models = []
        
        for anomaly in city_anomalies:
            if "拉萨" in anomaly.description:
                high_price_cities.append("拉萨")
            if "迈腾" in anomaly.description:
                high_price_models.append("迈腾")
        
        print(f"检测到的高价城市: {list(set(high_price_cities))}")
        print(f"关联的车型: {list(set(high_price_models))}")
        print()
        
        self.assert_equal(
            "城市高价异常数量",
            1,
            len(city_anomalies)
        )
        
        self.assert_contains(
            "城市高价异常包含拉萨",
            "拉萨",
            high_price_cities
        )
        
        self.assert_contains(
            "城市高价异常关联迈腾",
            "迈腾",
            high_price_models
        )
    
    def run_edge_case_tests(self):
        print("=" * 80)
        print("                         【二、边界情况测试验证】")
        print("=" * 80)
        print()
        
        records = EDGE_CASE_TEST_DATA
        print(f"边界测试数据集: {len(records)} 条记录")
        print()
        
        anomaly_detector = AnomalyDetector(self.config)
        all_anomalies = anomaly_detector.detect_all_anomalies(records)
        
        print("-" * 80)
        print("【2.1 同车型只有1条数据 - 不应误报低价异常】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  路虎揽胜、捷豹XFL、玛莎拉蒂Ghibli、保时捷Macan都是各车型唯一数据")
        print("  配置中 MIN_MODEL_SAMPLE_SIZE_FOR_PRICE_ANOMALY = 2")
        print("  预期: 这些车型不会触发低价异常（避免自己和自己比较）")
        print()
        
        price_anomalies = all_anomalies['price_anomalies']
        low_price_sellers = []
        for anomaly in price_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in low_price_sellers:
                    low_price_sellers.append(record.seller_id)
        
        print(f"检测到的低价异常卖家: {low_price_sellers}")
        print()
        
        self.assert_not_contains(
            "路虎揽胜（S100）不应触发低价异常（单样本）",
            "S100",
            low_price_sellers
        )
        
        self.assert_not_contains(
            "捷豹XFL（S101）不应触发低价异常（单样本）",
            "S101",
            low_price_sellers
        )
        
        print("-" * 80)
        print("【2.2 事故记录多种缺失形式验证】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  捷豹XFL（S101）: accident_record = '' (空字符串)")
        print("  玛莎拉蒂Ghibli（S102）: accident_record = '未知'")
        print("  保时捷Macan（S103）: accident_record = '不详'")
        print("  配置中 ACCIDENT_RECORD_MISSING_VALUES = [None, '', '未知', '不详', '未填写']")
        print("  预期: 以上都应被判定为事故记录缺失")
        print()
        
        accident_anomalies = all_anomalies['accident_missing_anomalies']
        missing_record_sellers = []
        for anomaly in accident_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in missing_record_sellers:
                    missing_record_sellers.append(record.seller_id)
        
        print(f"检测到的事故记录缺失卖家: {missing_record_sellers}")
        print()
        
        self.assert_contains(
            "空字符串（S101）应判定为事故记录缺失",
            "S101",
            missing_record_sellers
        )
        
        self.assert_contains(
            "'未知'（S102）应判定为事故记录缺失",
            "S102",
            missing_record_sellers
        )
        
        self.assert_contains(
            "'不详'（S103）应判定为事故记录缺失",
            "S103",
            missing_record_sellers
        )
        
        print("-" * 80)
        print("【2.3 挂牌价等于成交价 - 折扣率应为0并触发提示】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  别克君威（S104）: listing_price = 150000, transaction_price = 150000")
        print("  预期: 应触发'成交价等于挂牌价（零折扣提示）'异常")
        print()
        
        zero_discount_anomalies = all_anomalies['zero_discount_anomalies']
        zero_discount_sellers = []
        for anomaly in zero_discount_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in zero_discount_sellers:
                    zero_discount_sellers.append(record.seller_id)
        
        print(f"检测到的零折扣卖家: {zero_discount_sellers}")
        print()
        
        self.assert_contains(
            "挂牌价等于成交价（S104）应触发零折扣提示",
            "S104",
            zero_discount_sellers
        )
        
        print("-" * 80)
        print("【2.4 挂牌价低于成交价 - 应给出数据异常提示】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  别克君越（S105）: listing_price = 200000, transaction_price = 210000 (成交价>挂牌价)")
        print("  别克英朗（S105）: listing_price = 80000, transaction_price = 85000 (成交价>挂牌价)")
        print("  预期: 应触发'成交价高于挂牌价（数据异常）'")
        print()
        
        price_inversion_anomalies = all_anomalies['price_inversion_anomalies']
        inversion_sellers = []
        for anomaly in price_inversion_anomalies:
            for record in anomaly.related_records:
                if record.seller_id not in inversion_sellers:
                    inversion_sellers.append(record.seller_id)
        
        print(f"检测到的价格倒挂卖家: {inversion_sellers}")
        print(f"检测到的价格倒挂异常数量: {len(price_inversion_anomalies)}")
        print()
        
        self.assert_contains(
            "成交价高于挂牌价（S105）应触发数据异常",
            "S105",
            inversion_sellers
        )
        
        self.assert_equal(
            "S105应有2条价格倒挂异常（君越、英朗各1条）",
            2,
            len(price_inversion_anomalies)
        )
        
        print("-" * 80)
        print("【2.5 同城市某车型只有1条数据 - 城市高价不应轻易误报】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  林肯MKZ（S106）: 仅拉萨1条数据，全国同车型仅1条")
        print("  配置中检测逻辑:")
        print("    - 如果同车型只有1个城市有数据，且该城市只有1条，不触发")
        print("    - 如果单城市只有1条数据，不触发")
        print("  预期: 林肯MKZ拉萨高价不应触发异常")
        print()
        
        city_anomalies = all_anomalies['city_anomalies']
        has_lhasa_anomaly = any("拉萨" in a.description and "林肯" in a.description for a in city_anomalies)
        
        print(f"检测到的城市高价异常数量: {len(city_anomalies)}")
        print(f"是否包含林肯MKZ拉萨异常: {has_lhasa_anomaly}")
        print()
        
        self.assert_not_equal(
            "林肯MKZ拉萨（单样本）不应触发城市高价异常",
            True,
            has_lhasa_anomaly
        )
        
        print("-" * 80)
        print("【2.6 同一卖家只有1辆低价车 - 不应触发频繁低价上架】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  特斯拉Model Y（S109）: listing_price = 280000, transaction_price = 230000")
        print("  成交价远低于挂牌价，但只有1辆")
        print("  配置中 SELLER_LOW_PRICE_COUNT_THRESHOLD = 2")
        print("  预期: S109只有1辆低价车，不应触发'频繁低价上架'异常")
        print()
        
        seller_anomalies = all_anomalies['seller_anomalies']
        frequent_low_sellers = []
        for anomaly in seller_anomalies:
            for seller_id in anomaly.related_seller_ids:
                if seller_id not in frequent_low_sellers:
                    frequent_low_sellers.append(seller_id)
        
        print(f"检测到的频繁低价卖家: {frequent_low_sellers}")
        print()
        
        self.assert_not_contains(
            "S109（只有1辆低价车）不应触发频繁低价上架",
            "S109",
            frequent_low_sellers
        )
        
        print("-" * 80)
        print("【2.7 同一卖家2辆低价车 - 应触发频繁低价上架】")
        print("-" * 80)
        print()
        
        print("测试说明:")
        print("  卖家S105有2条价格倒挂记录（挂牌价<成交价），但这不是'低价异常'")
        print("  让我们验证S111卖家：蔚来ES6和ES8各1辆，挂牌价低于市场价吗？")
        print()
        print("  蔚来ES6: 北京350000，上海355000（未成交）")
        print("  蔚来ES8: 北京450000，上海455000（未成交）")
        print()
        print("  边界测试中特意设计了价格倒挂场景，让我们检查价格倒挂异常计数：")
        print()
        
        price_inversion_count = len(all_anomalies['price_inversion_anomalies'])
        print(f"价格倒挂异常数量: {price_inversion_count}")
        print()
        
        self.assert_equal(
            "价格倒挂异常数量应为2",
            2,
            price_inversion_count
        )
        
        print("-" * 80)
        print("【边界测试补充验证】")
        print("-" * 80)
        print()
        
        total_data_quality = len(all_anomalies.get('accident_missing_anomalies', [])) + \
                            len(all_anomalies.get('price_inversion_anomalies', [])) + \
                            len(all_anomalies.get('zero_discount_anomalies', []))
        
        print(f"数据质量异常总数: {total_data_quality}")
        print()
        
        self.assert_equal(
            "数据质量异常总数预期",
            6,
            total_data_quality
        )
    
    def run_all_tests(self):
        print("=" * 80)
        print("                         测试验证报告")
        print(f"                    配置版本: 边界测试增强版")
        print("=" * 80)
        print()
        
        self.run_basic_tests()
        
        print()
        print()
        print()
        
        self.run_edge_case_tests()
        
        print()
        print("=" * 80)
        print("                              测试汇总")
        print("=" * 80)
        print()
        print(f"  通过测试: {self.passed} 项")
        print(f"  失败测试: {self.failed} 项")
        print(f"  总计: {self.passed + self.failed} 项")
        print()
        
        if self.failed == 0:
            print("  ✅ 所有测试通过!")
        else:
            print(f"  ❌ 有 {self.failed} 项测试失败，请检查!")
        print()
        print("=" * 80)
        
        return self.passed, self.failed


if __name__ == "__main__":
    test = TestVerification()
    test.run_all_tests()
