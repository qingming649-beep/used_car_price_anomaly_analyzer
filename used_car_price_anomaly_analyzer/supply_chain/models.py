from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime


@dataclass
class OrderRecord:
    order_id: str
    customer: str
    product: str
    order_time: datetime
    promised_ship_time: datetime
    actual_ship_time: Optional[datetime]
    promised_delivery_time: datetime
    actual_delivery_time: Optional[datetime]
    warehouse: str
    logistics_provider: str
    order_status: str
    anomaly_remark: Optional[str]
    
    @property
    def ship_delay_hours(self) -> Optional[float]:
        if self.actual_ship_time is None:
            return None
        delay = (self.actual_ship_time - self.promised_ship_time).total_seconds() / 3600
        return max(0, delay)
    
    @property
    def delivery_delay_hours(self) -> Optional[float]:
        if self.actual_delivery_time is None:
            return None
        delay = (self.actual_delivery_time - self.promised_delivery_time).total_seconds() / 3600
        return max(0, delay)
    
    @property
    def is_shipped(self) -> bool:
        return self.actual_ship_time is not None
    
    @property
    def is_delivered(self) -> bool:
        return self.actual_delivery_time is not None
    
    @property
    def is_ship_delayed(self) -> bool:
        if self.ship_delay_hours is None:
            return False
        return self.ship_delay_hours > 0
    
    @property
    def is_delivery_delayed(self) -> bool:
        if self.delivery_delay_hours is None:
            return False
        return self.delivery_delay_hours > 0
    
    @property
    def is_cancelled(self) -> bool:
        return self.order_status.lower() in ["已取消", "取消", "cancelled", "canceled"]


@dataclass
class WarehouseStatistics:
    warehouse: str
    total_orders: int
    shipped_orders: int
    delivered_orders: int
    avg_ship_delay_hours: float
    avg_delivery_delay_hours: float
    ship_delay_rate: float
    delivery_delay_rate: float
    cancelled_orders: int


@dataclass
class LogisticsStatistics:
    logistics_provider: str
    total_orders: int
    shipped_orders: int
    delivered_orders: int
    avg_ship_delay_hours: float
    avg_delivery_delay_hours: float
    ship_delay_rate: float
    delivery_delay_rate: float
    anomaly_rate: float


@dataclass
class DailyStatistics:
    date: str
    total_orders: int
    shipped_orders: int
    delivered_orders: int
    ship_delay_count: int
    delivery_delay_count: int
    cancelled_orders: int


@dataclass
class Anomaly:
    anomaly_type: str
    severity: str
    description: str
    related_orders: List[OrderRecord]
    
    @property
    def related_warehouses(self) -> List[str]:
        return list(set(o.warehouse for o in self.related_orders))
    
    @property
    def related_logistics(self) -> List[str]:
        return list(set(o.logistics_provider for o in self.related_orders))
    
    @property
    def related_order_ids(self) -> List[str]:
        return [o.order_id for o in self.related_orders]
