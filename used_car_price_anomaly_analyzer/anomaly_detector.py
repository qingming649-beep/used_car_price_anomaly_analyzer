from typing import List, Dict, DefaultDict, Optional
from collections import defaultdict
from models import UsedCarRecord, Anomaly
from config import AnalysisConfig, DEFAULT_CONFIG


class AnomalyDetector:
    ANOMALY_CATEGORY_DATA_QUALITY = "数据质量异常"
    ANOMALY_CATEGORY_PRICE_RISK = "价格风险异常"
    
    ANOMALY_TYPE_ACCIDENT_MISSING = "事故记录标注缺失"
    ANOMALY_TYPE_PRICE_INVERSION = "成交价高于挂牌价（数据异常）"
    ANOMALY_TYPE_ZERO_DISCOUNT = "成交价等于挂牌价（零折扣提示）"
    ANOMALY_TYPE_LOW_PRICE = "价格明显低于同类车"
    ANOMALY_TYPE_SELLER_FREQUENT_LOW_PRICE = "同一卖家频繁低价上架"
    ANOMALY_TYPE_CITY_HIGH_PRICE = "某城市成交价异常偏高"
    
    DATA_QUALITY_ANOMALY_TYPES = [
        ANOMALY_TYPE_ACCIDENT_MISSING,
        ANOMALY_TYPE_PRICE_INVERSION,
        ANOMALY_TYPE_ZERO_DISCOUNT,
    ]
    
    PRICE_RISK_ANOMALY_TYPES = [
        ANOMALY_TYPE_LOW_PRICE,
        ANOMALY_TYPE_SELLER_FREQUENT_LOW_PRICE,
        ANOMALY_TYPE_CITY_HIGH_PRICE,
    ]
    
    def __init__(self, config: AnalysisConfig = None):
        self.config = config or DEFAULT_CONFIG
    
    @classmethod
    def get_anomaly_category(cls, anomaly_type: str) -> str:
        if anomaly_type in cls.DATA_QUALITY_ANOMALY_TYPES:
            return cls.ANOMALY_CATEGORY_DATA_QUALITY
        return cls.ANOMALY_CATEGORY_PRICE_RISK
    
    def detect_data_quality_anomalies(self, records: List[UsedCarRecord]) -> Dict[str, List[Anomaly]]:
        anomalies = {
            'accident_missing_anomalies': [],
            'price_inversion_anomalies': [],
            'zero_discount_anomalies': [],
        }
        
        for record in records:
            if record.accident_record in self.config.ACCIDENT_RECORD_MISSING_VALUES:
                anomalies['accident_missing_anomalies'].append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_ACCIDENT_MISSING,
                    severity=self.config.ACCIDENT_RECORD_MISSING_SEVERITY,
                    description=f"{record.brand} {record.model} ({record.year}年) 事故记录标注异常 "
                               f"(当前值: {repr(record.accident_record)})，卖家: {record.seller_id}",
                    related_records=[record]
                ))
            
            if record.transaction_price is not None:
                if record.transaction_price > record.listing_price:
                    anomalies['price_inversion_anomalies'].append(Anomaly(
                        anomaly_type=self.ANOMALY_TYPE_PRICE_INVERSION,
                        severity=self.config.PRICE_INVERSION_SEVERITY,
                        description=f"{record.brand} {record.model} ({record.year}年) 成交价 {record.transaction_price} 元 "
                                   f"高于挂牌价 {record.listing_price} 元，数据可能存在问题，卖家: {record.seller_id}",
                        related_records=[record]
                    ))
                elif record.transaction_price == record.listing_price:
                    anomalies['zero_discount_anomalies'].append(Anomaly(
                        anomaly_type=self.ANOMALY_TYPE_ZERO_DISCOUNT,
                        severity=self.config.ZERO_DISCOUNT_SEVERITY,
                        description=f"{record.brand} {record.model} ({record.year}年) 成交价等于挂牌价（无折扣），"
                                   f"挂牌价=成交价={record.listing_price} 元，卖家: {record.seller_id}",
                        related_records=[record]
                    ))
        
        return anomalies
    
    def detect_price_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        model_price_map: DefaultDict[tuple, Dict] = defaultdict(lambda: {
            'prices': [],
            'years': [],
            'mileages': [],
            'count': 0
        })
        
        for record in records:
            key = (record.brand, record.model)
            model_price_map[key]['prices'].append(record.listing_price)
            model_price_map[key]['years'].append(record.year)
            model_price_map[key]['mileages'].append(record.mileage)
            model_price_map[key]['count'] += 1
        
        model_baseline = {}
        for key, data in model_price_map.items():
            if data['count'] < self.config.MIN_MODEL_SAMPLE_SIZE_FOR_PRICE_ANOMALY:
                continue
            
            avg_price = sum(data['prices']) / len(data['prices'])
            avg_year = sum(data['years']) / len(data['years'])
            avg_mileage = sum(data['mileages']) / len(data['mileages'])
            model_baseline[key] = {
                'avg_price': avg_price,
                'avg_year': avg_year,
                'avg_mileage': avg_mileage
            }
        
        for record in records:
            key = (record.brand, record.model)
            if key not in model_baseline:
                continue
            
            baseline = model_baseline[key]
            
            year_factor = (record.year - baseline['avg_year']) * self.config.YEAR_PRICE_FACTOR
            mileage_factor = (baseline['avg_mileage'] - record.mileage) * self.config.MILEAGE_PRICE_FACTOR
            expected_price = baseline['avg_price'] + year_factor + mileage_factor
            
            if record.listing_price < expected_price * (1 - self.config.PRICE_LOW_THRESHOLD):
                discount_percent = (expected_price - record.listing_price) / expected_price * 100
                
                if discount_percent > self.config.PRICE_LOW_SEVERE_THRESHOLD * 100:
                    severity = "高"
                else:
                    severity = "中"
                
                anomalies.append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_LOW_PRICE,
                    severity=severity,
                    description=f"{record.brand} {record.model} ({record.year}年, {record.mileage}万公里) "
                               f"挂牌价 {record.listing_price:.0f} 元，比预期价格 {expected_price:.0f} 元低 {discount_percent:.1f}%",
                    related_records=[record]
                ))
        
        return anomalies
    
    def detect_accident_record_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        for record in records:
            if record.accident_record in self.config.ACCIDENT_RECORD_MISSING_VALUES:
                anomalies.append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_ACCIDENT_MISSING,
                    severity=self.config.ACCIDENT_RECORD_MISSING_SEVERITY,
                    description=f"{record.brand} {record.model} ({record.year}年) 缺少事故记录标注 "
                               f"(当前值: {repr(record.accident_record)})，卖家: {record.seller_id}",
                    related_records=[record]
                ))
        
        return anomalies
    
    def detect_price_inversion_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        for record in records:
            if (record.transaction_price is not None and 
                record.transaction_price > record.listing_price):
                anomalies.append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_PRICE_INVERSION,
                    severity=self.config.PRICE_INVERSION_SEVERITY,
                    description=f"{record.brand} {record.model} ({record.year}年) 成交价 {record.transaction_price} 元 "
                               f"高于挂牌价 {record.listing_price} 元，数据可能存在问题，卖家: {record.seller_id}",
                    related_records=[record]
                ))
        
        return anomalies
    
    def detect_zero_discount_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        for record in records:
            if (record.transaction_price is not None and 
                record.transaction_price == record.listing_price):
                anomalies.append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_ZERO_DISCOUNT,
                    severity=self.config.ZERO_DISCOUNT_SEVERITY,
                    description=f"{record.brand} {record.model} ({record.year}年) 成交价等于挂牌价（无折扣），"
                               f"挂牌价=成交价={record.listing_price} 元，卖家: {record.seller_id}",
                    related_records=[record]
                ))
        
        return anomalies
    
    def detect_seller_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        seller_listings: DefaultDict[str, List[UsedCarRecord]] = defaultdict(list)
        for record in records:
            seller_listings[record.seller_id].append(record)
        
        model_avg_prices: DefaultDict[tuple, List[Dict]] = defaultdict(list)
        for record in records:
            key = (record.brand, record.model, record.year)
            model_avg_prices[key].append({'price': record.listing_price, 'seller': record.seller_id})
        
        for seller_id, listings in seller_listings.items():
            low_price_count = 0
            low_price_records = []
            
            for record in listings:
                key = (record.brand, record.model, record.year)
                if key in model_avg_prices:
                    other_seller_prices = [
                        p['price'] for p in model_avg_prices[key] if p['seller'] != seller_id
                    ]
                    if not other_seller_prices:
                        continue
                    
                    baseline = sum(other_seller_prices) / len(other_seller_prices)
                    if record.listing_price < baseline * (1 - self.config.PRICE_LOW_THRESHOLD):
                        low_price_count += 1
                        low_price_records.append(record)
            
            if low_price_count >= self.config.SELLER_LOW_PRICE_COUNT_THRESHOLD:
                anomalies.append(Anomaly(
                    anomaly_type=self.ANOMALY_TYPE_SELLER_FREQUENT_LOW_PRICE,
                    severity="高",
                    description=f"卖家 {seller_id} 有 {low_price_count} 辆车低于市场价15%以上，可能存在风险",
                    related_records=low_price_records
                ))
        
        return anomalies
    
    def detect_city_price_anomalies(self, records: List[UsedCarRecord]) -> List[Anomaly]:
        anomalies = []
        
        model_city_prices: DefaultDict[tuple, DefaultDict[str, List[Dict]]] = defaultdict(
            lambda: defaultdict(list)
        )
        
        for record in records:
            key = (record.brand, record.model)
            model_city_prices[key][record.registration_city].append({
                'price': record.transaction_price if record.transaction_price else record.listing_price,
                'year': record.year,
                'mileage': record.mileage
            })
        
        for model_key, city_data in model_city_prices.items():
            brand, model = model_key
            
            total_cars = sum(len(cars) for cars in city_data.values())
            if total_cars < self.config.MIN_MODEL_SAMPLE_SIZE_FOR_CITY_ANOMALY:
                continue
            
            all_prices = []
            for city, cars in city_data.items():
                for car_data in cars:
                    all_prices.append(car_data['price'])
            
            overall_avg = sum(all_prices) / len(all_prices)
            
            for city, cars in city_data.items():
                if len(city_data) == 1:
                    continue
                
                city_prices = [c['price'] for c in cars]
                city_avg = sum(city_prices) / len(city_prices)
                deviation = (city_avg - overall_avg) / overall_avg
                
                if deviation > self.config.PRICE_HIGH_THRESHOLD:
                    if len(cars) == 1 and deviation < self.config.PRICE_HIGH_THRESHOLD * 2:
                        continue
                    
                    anomalies.append(Anomaly(
                        anomaly_type=self.ANOMALY_TYPE_CITY_HIGH_PRICE,
                        severity="中",
                        description=f"{brand} {model} 在 {city} 的均价 {city_avg:.0f} 元，"
                                   f"比全国均价 {overall_avg:.0f} 元高 {deviation*100:.1f}%",
                        related_records=[]
                    ))
        
        return anomalies
    
    def detect_all_anomalies(self, records: List[UsedCarRecord]) -> Dict[str, List[Anomaly]]:
        return {
            'price_anomalies': self.detect_price_anomalies(records),
            'accident_missing_anomalies': self.detect_accident_record_anomalies(records),
            'price_inversion_anomalies': self.detect_price_inversion_anomalies(records),
            'zero_discount_anomalies': self.detect_zero_discount_anomalies(records),
            'seller_anomalies': self.detect_seller_anomalies(records),
            'city_anomalies': self.detect_city_price_anomalies(records)
        }
    
    @staticmethod
    def categorize_anomalies(all_anomalies: Dict[str, List[Anomaly]]) -> Dict[str, List[Anomaly]]:
        data_quality_anomalies = []
        price_risk_anomalies = []
        
        category_mapping = {
            'accident_missing_anomalies': AnomalyDetector.ANOMALY_CATEGORY_DATA_QUALITY,
            'price_inversion_anomalies': AnomalyDetector.ANOMALY_CATEGORY_DATA_QUALITY,
            'zero_discount_anomalies': AnomalyDetector.ANOMALY_CATEGORY_DATA_QUALITY,
            'price_anomalies': AnomalyDetector.ANOMALY_CATEGORY_PRICE_RISK,
            'seller_anomalies': AnomalyDetector.ANOMALY_CATEGORY_PRICE_RISK,
            'city_anomalies': AnomalyDetector.ANOMALY_CATEGORY_PRICE_RISK,
        }
        
        for key, anomalies in all_anomalies.items():
            category = category_mapping.get(key)
            if category == AnomalyDetector.ANOMALY_CATEGORY_DATA_QUALITY:
                data_quality_anomalies.extend(anomalies)
            elif category == AnomalyDetector.ANOMALY_CATEGORY_PRICE_RISK:
                price_risk_anomalies.extend(anomalies)
        
        return {
            'data_quality': data_quality_anomalies,
            'price_risk': price_risk_anomalies
        }
    
    @staticmethod
    def get_anomalies_by_type(all_anomalies: Dict[str, List[Anomaly]], anomaly_type: str) -> List[Anomaly]:
        type_mapping = {
            'price': 'price_anomalies',
            '事故': 'accident_missing_anomalies',
            '卖家': 'seller_anomalies',
            '城市': 'city_anomalies',
            'price_inversion': 'price_inversion_anomalies',
            'zero_discount': 'zero_discount_anomalies',
        }
        key = type_mapping.get(anomaly_type, anomaly_type)
        return all_anomalies.get(key, [])
    
    @staticmethod
    def get_all_anomaly_records(all_anomalies: Dict[str, List[Anomaly]]) -> List[UsedCarRecord]:
        records = []
        for anomaly_list in all_anomalies.values():
            for anomaly in anomaly_list:
                records.extend(anomaly.related_records)
        return list(set(records))
