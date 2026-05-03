from dataclasses import dataclass
from typing import List, Optional


@dataclass
class UsedCarRecord:
    brand: str
    model: str
    year: int
    mileage: float
    registration_city: str
    displacement: float
    accident_record: Optional[str]
    listing_price: float
    transaction_price: Optional[float]
    days_on_shelf: int
    seller_id: str
    
    @property
    def discount_rate(self) -> Optional[float]:
        if self.transaction_price is None or self.listing_price <= 0:
            return None
        return (self.listing_price - self.transaction_price) / self.listing_price


@dataclass
class BrandStatistics:
    brand: str
    total_cars: int
    avg_listing_price: float
    avg_transaction_price: float
    avg_discount_rate: float
    avg_days_on_shelf: float


@dataclass
class ModelStatistics:
    brand: str
    model: str
    total_cars: int
    avg_listing_price: float
    avg_transaction_price: float
    avg_discount_rate: float
    avg_days_on_shelf: float
    avg_year: float
    avg_mileage: float


@dataclass
class Anomaly:
    anomaly_type: str
    severity: str
    description: str
    related_records: List[UsedCarRecord]
    
    @property
    def related_seller_ids(self) -> List[str]:
        return list(set(r.seller_id for r in self.related_records))
    
    @property
    def related_cities(self) -> List[str]:
        return list(set(r.registration_city for r in self.related_records))
