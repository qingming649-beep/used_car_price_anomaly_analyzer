from typing import List, Dict, DefaultDict
from collections import defaultdict
from models import UsedCarRecord, BrandStatistics, ModelStatistics


class StatisticsAnalyzer:
    
    @staticmethod
    def calculate_brand_statistics(records: List[UsedCarRecord]) -> List[BrandStatistics]:
        brand_data: DefaultDict[str, Dict] = defaultdict(lambda: {
            'listing_prices': [],
            'transaction_prices': [],
            'discount_rates': [],
            'days_on_shelf': [],
            'count': 0
        })
        
        for record in records:
            brand = record.brand
            brand_data[brand]['listing_prices'].append(record.listing_price)
            if record.transaction_price is not None:
                brand_data[brand]['transaction_prices'].append(record.transaction_price)
                discount = (record.listing_price - record.transaction_price) / record.listing_price
                brand_data[brand]['discount_rates'].append(discount)
            brand_data[brand]['days_on_shelf'].append(record.days_on_shelf)
            brand_data[brand]['count'] += 1
        
        results = []
        for brand, data in brand_data.items():
            results.append(BrandStatistics(
                brand=brand,
                total_cars=data['count'],
                avg_listing_price=sum(data['listing_prices']) / len(data['listing_prices']) if data['listing_prices'] else 0,
                avg_transaction_price=sum(data['transaction_prices']) / len(data['transaction_prices']) if data['transaction_prices'] else 0,
                avg_discount_rate=sum(data['discount_rates']) / len(data['discount_rates']) if data['discount_rates'] else 0,
                avg_days_on_shelf=sum(data['days_on_shelf']) / len(data['days_on_shelf']) if data['days_on_shelf'] else 0
            ))
        
        return sorted(results, key=lambda x: x.total_cars, reverse=True)
    
    @staticmethod
    def calculate_model_statistics(records: List[UsedCarRecord]) -> List[ModelStatistics]:
        model_data: DefaultDict[tuple, Dict] = defaultdict(lambda: {
            'listing_prices': [],
            'transaction_prices': [],
            'discount_rates': [],
            'days_on_shelf': [],
            'years': [],
            'mileages': [],
            'count': 0,
            'brand': ''
        })
        
        for record in records:
            key = (record.brand, record.model)
            model_data[key]['brand'] = record.brand
            model_data[key]['listing_prices'].append(record.listing_price)
            if record.transaction_price is not None:
                model_data[key]['transaction_prices'].append(record.transaction_price)
                discount = (record.listing_price - record.transaction_price) / record.listing_price
                model_data[key]['discount_rates'].append(discount)
            model_data[key]['days_on_shelf'].append(record.days_on_shelf)
            model_data[key]['years'].append(record.year)
            model_data[key]['mileages'].append(record.mileage)
            model_data[key]['count'] += 1
        
        results = []
        for (brand, model), data in model_data.items():
            results.append(ModelStatistics(
                brand=data['brand'],
                model=model,
                total_cars=data['count'],
                avg_listing_price=sum(data['listing_prices']) / len(data['listing_prices']) if data['listing_prices'] else 0,
                avg_transaction_price=sum(data['transaction_prices']) / len(data['transaction_prices']) if data['transaction_prices'] else 0,
                avg_discount_rate=sum(data['discount_rates']) / len(data['discount_rates']) if data['discount_rates'] else 0,
                avg_days_on_shelf=sum(data['days_on_shelf']) / len(data['days_on_shelf']) if data['days_on_shelf'] else 0,
                avg_year=sum(data['years']) / len(data['years']) if data['years'] else 0,
                avg_mileage=sum(data['mileages']) / len(data['mileages']) if data['mileages'] else 0
            ))
        
        return sorted(results, key=lambda x: (x.brand, x.total_cars), reverse=True)
    
    @staticmethod
    def get_brand_stat_by_name(stats: List[BrandStatistics], brand_name: str) -> BrandStatistics:
        for stat in stats:
            if stat.brand == brand_name:
                return stat
        return None
    
    @staticmethod
    def get_model_stat_by_name(stats: List[ModelStatistics], brand_name: str, model_name: str) -> ModelStatistics:
        for stat in stats:
            if stat.brand == brand_name and stat.model == model_name:
                return stat
        return None
