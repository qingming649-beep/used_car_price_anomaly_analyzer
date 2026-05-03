from typing import List, Dict
from datetime import datetime
from models import BrandStatistics, ModelStatistics, Anomaly, UsedCarRecord


class ReportGenerator:
    
    @staticmethod
    def format_currency(amount: float) -> str:
        if amount >= 10000:
            return f"{amount/10000:.1f}万"
        return f"{amount:.0f}"
    
    @staticmethod
    def generate_brand_stats_report(stats: List[BrandStatistics]) -> str:
        lines = []
        lines.append("-" * 80)
        lines.append(f"{'品牌':<10}{'车辆数':<10}{'平均挂牌价':<15}{'平均成交价':<15}{'平均折扣':<12}{'库存周转天数':<15}")
        lines.append("-" * 80)
        for stat in stats:
            lines.append(f"{stat.brand:<10}"
                        f"{stat.total_cars:<10}"
                        f"{ReportGenerator.format_currency(stat.avg_listing_price):<15}"
                        f"{ReportGenerator.format_currency(stat.avg_transaction_price):<15}"
                        f"{stat.avg_discount_rate*100:.1f}%{'':<7}"
                        f"{stat.avg_days_on_shelf:.1f}天")
        return "\n".join(lines)
    
    @staticmethod
    def generate_model_stats_report(stats: List[ModelStatistics]) -> str:
        lines = []
        lines.append("-" * 80)
        lines.append(f"{'品牌车型':<18}{'车辆数':<8}{'均价':<12}{'成交价':<12}{'折扣':<8}{'周转天数':<10}{'平均年份':<10}{'平均里程':<12}")
        lines.append("-" * 80)
        for stat in stats:
            model_name = f"{stat.brand} {stat.model}"
            lines.append(f"{model_name:<18}"
                        f"{stat.total_cars:<8}"
                        f"{ReportGenerator.format_currency(stat.avg_listing_price):<12}"
                        f"{ReportGenerator.format_currency(stat.avg_transaction_price):<12}"
                        f"{stat.avg_discount_rate*100:.1f}%{'':<4}"
                        f"{stat.avg_days_on_shelf:.1f}天{'':<3}"
                        f"{stat.avg_year:.0f}{'':<6}"
                        f"{stat.avg_mileage:.1f}万")
        return "\n".join(lines)
    
    @staticmethod
    def format_anomaly_list(anomalies: List[Anomaly], start_count: int = 1) -> tuple:
        lines = []
        current_count = start_count
        
        anomaly_type_groups = {}
        for anomaly in anomalies:
            if anomaly.anomaly_type not in anomaly_type_groups:
                anomaly_type_groups[anomaly.anomaly_type] = []
            anomaly_type_groups[anomaly.anomaly_type].append(anomaly)
        
        for anomaly_type, group_anomalies in anomaly_type_groups.items():
            lines.append(f"[{anomaly_type}]")
            lines.append("-" * 80)
            
            for anomaly in group_anomalies:
                severity_mark = "★★★" if anomaly.severity == "高" else ("★★☆" if anomaly.severity == "中" else "★☆☆")
                lines.append(f"{current_count}. [{anomaly.severity}] {severity_mark}")
                lines.append(f"   异常类型: {anomaly.anomaly_type}")
                lines.append(f"   详细描述: {anomaly.description}")
                if anomaly.related_records:
                    lines.append(f"   相关记录:")
                    for record in anomaly.related_records:
                        trans_price = ReportGenerator.format_currency(record.transaction_price) if record.transaction_price else "未成交"
                        lines.append(f"      - {record.brand} {record.model} | {record.year}年 | {record.mileage}万公里 | "
                                    f"挂牌价:{ReportGenerator.format_currency(record.listing_price)} | 成交价:{trans_price} | "
                                    f"城市:{record.registration_city} | 卖家:{record.seller_id}")
                lines.append("")
                current_count += 1
        
        return lines, current_count
    
    @staticmethod
    def generate_anomaly_report(categorized_anomalies: Dict[str, List[Anomaly]]) -> str:
        lines = []
        
        data_quality_anomalies = categorized_anomalies.get('data_quality', [])
        price_risk_anomalies = categorized_anomalies.get('price_risk', [])
        
        total_anomalies = len(data_quality_anomalies) + len(price_risk_anomalies)
        
        if total_anomalies == 0:
            lines.append("未检测到异常。")
            return "\n".join(lines)
        
        lines.append(f"共检测到 {total_anomalies} 项异常:")
        lines.append("")
        
        current_count = 1
        
        if data_quality_anomalies:
            lines.append("=" * 80)
            lines.append("【三-1、数据质量异常】")
            lines.append("=" * 80)
            lines.append(f"共 {len(data_quality_anomalies)} 项")
            lines.append("")
            
            formatted, current_count = ReportGenerator.format_anomaly_list(
                data_quality_anomalies, current_count
            )
            lines.extend(formatted)
        
        if price_risk_anomalies:
            lines.append("=" * 80)
            lines.append("【三-2、价格风险异常】")
            lines.append("=" * 80)
            lines.append(f"共 {len(price_risk_anomalies)} 项")
            lines.append("")
            
            formatted, current_count = ReportGenerator.format_anomaly_list(
                price_risk_anomalies, current_count
            )
            lines.extend(formatted)
        
        return "\n".join(lines)
    
    @staticmethod
    def print_full_report(
        brand_stats: List[BrandStatistics],
        model_stats: List[ModelStatistics],
        categorized_anomalies: Dict[str, List[Anomaly]],
        record_count: int
    ) -> None:
        print("=" * 80)
        print("                    二手车价格异常分析报告")
        print(f"                    生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 80)
        print()
        
        print(f"正在加载示例数据...")
        print(f"共加载 {record_count} 条二手车记录。")
        print()
        
        print("【一、品牌统计分析】")
        print(ReportGenerator.generate_brand_stats_report(brand_stats))
        print()
        
        print("【二、车型统计分析】")
        print(ReportGenerator.generate_model_stats_report(model_stats))
        print()
        
        print("【三、异常检测结果】")
        print("=" * 80)
        print(ReportGenerator.generate_anomaly_report(categorized_anomalies))
        
        print()
        print("=" * 80)
        print("                              报告结束")
        print("=" * 80)
