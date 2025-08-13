from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from app.schemas.url import URLResponse
import pytz

class AnalyticsBase(BaseModel):
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None

class AnalyticsCreate(AnalyticsBase):
    url_id: int

class AnalyticsResponse(AnalyticsBase):
    id: int
    url_id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True

class AnalyticsWithUrl(AnalyticsResponse):
    url: URLResponse
    
    class Config:
        from_attributes = True

class AnalyticsSummary(BaseModel):
    total_clicks: int
    unique_ips: int
    top_referrers: dict
    clicks_by_day: dict

# Обновленная схема для детальных кликов
class AnalyticsClickDetail(BaseModel):
    id: int
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    referrer: Optional[str] = None
    timestamp: datetime
    readable_timestamp: Optional[str] = None  # Новое поле
    
    class Config:
        from_attributes = True
        
        @staticmethod
        def format_timestamp(timestamp: datetime) -> str:
            """Форматирует timestamp в читаемый вид по Московскому времени"""
            if timestamp:
                # Конвертируем в московское время (UTC+3)
                moscow_tz = pytz.timezone('Europe/Moscow')
                if timestamp.tzinfo is None:
                    # Если время без таймзоны, считаем его UTC
                    utc_tz = pytz.UTC
                    timestamp = utc_tz.localize(timestamp)
                
                moscow_time = timestamp.astimezone(moscow_tz)
                return moscow_time.strftime('%Y-%m-%d %H:%M:%S')
            return None

# Добавим обработчик для автоматического форматирования
def analytics_click_detail_serializer(analytics_obj):
    """Сериализатор для добавления читаемой даты"""
    from app.schemas.analytics import AnalyticsClickDetail
    
    # Создаем базовый объект
    base_data = {
        'id': analytics_obj.id,
        'ip_address': analytics_obj.ip_address,
        'user_agent': analytics_obj.user_agent,
        'referrer': analytics_obj.referrer,
        'timestamp': analytics_obj.timestamp
    }
    
    # Добавляем читаемую дату
    if analytics_obj.timestamp:
        import pytz
        moscow_tz = pytz.timezone('Europe/Moscow')
        if analytics_obj.timestamp.tzinfo is None:
            utc_tz = pytz.UTC
            timestamp = utc_tz.localize(analytics_obj.timestamp)
        else:
            timestamp = analytics_obj.timestamp
        
        moscow_time = timestamp.astimezone(moscow_tz)
        base_data['readable_timestamp'] = moscow_time.strftime('%Y-%m-%d %H:%M:%S')
    
    return AnalyticsClickDetail(**base_data)