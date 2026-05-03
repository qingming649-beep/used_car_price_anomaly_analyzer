from dataclasses import dataclass


@dataclass
class AnalysisConfig:
    PRICE_LOW_THRESHOLD: float = 0.15
    PRICE_LOW_SEVERE_THRESHOLD: float = 0.25
    PRICE_HIGH_THRESHOLD: float = 0.12
    YEAR_PRICE_FACTOR: float = 10000.0
    MILEAGE_PRICE_FACTOR: float = 2000.0
    SELLER_LOW_PRICE_COUNT_THRESHOLD: int = 2
    MIN_MODEL_SAMPLE_SIZE_FOR_PRICE_ANOMALY: int = 2
    MIN_MODEL_SAMPLE_SIZE_FOR_CITY_ANOMALY: int = 3
    ACCIDENT_RECORD_MISSING_VALUES = [None, "", "未知", "不详", "未填写"]
    ACCIDENT_RECORD_MISSING_SEVERITY: str = "中"
    PRICE_INVERSION_SEVERITY: str = "高"
    ZERO_DISCOUNT_SEVERITY: str = "低"


DEFAULT_CONFIG = AnalysisConfig()
