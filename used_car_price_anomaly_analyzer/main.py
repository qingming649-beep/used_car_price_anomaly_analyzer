from sample_data import SAMPLE_DATA
from statistics import StatisticsAnalyzer
from anomaly_detector import AnomalyDetector
from reporter import ReportGenerator


def main():
    records = SAMPLE_DATA
    
    stats_analyzer = StatisticsAnalyzer()
    brand_stats = stats_analyzer.calculate_brand_statistics(records)
    model_stats = stats_analyzer.calculate_model_statistics(records)
    
    anomaly_detector = AnomalyDetector()
    all_anomalies = anomaly_detector.detect_all_anomalies(records)
    
    categorized_anomalies = AnomalyDetector.categorize_anomalies(all_anomalies)
    
    ReportGenerator.print_full_report(
        brand_stats=brand_stats,
        model_stats=model_stats,
        categorized_anomalies=categorized_anomalies,
        record_count=len(records)
    )


if __name__ == "__main__":
    main()
