from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.database import get_db
from app.models.url import URL
from app.models.analytics import Analytics
from app.schemas.analytics import AnalyticsSummary, AnalyticsClickDetail
from datetime import datetime, timedelta
from typing import Optional, List
import pytz

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.get("/summary/{short_code}", response_model=AnalyticsSummary)
async def get_analytics_summary(
    short_code: str,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db)
):
    """Получает сводную аналитику по короткой ссылке"""
    
    # Находим URL
    result = await db.execute(select(URL).filter(URL.short_code == short_code))
    db_url = result.scalar_one_or_none()
    
    if not db_url:
        raise HTTPException(
            status_code=404,
            detail="URL not found"
        )
    
    # Определяем период
    since_date = datetime.utcnow() - timedelta(days=days)
    
    # Общее количество кликов
    total_clicks_result = await db.execute(
        select(func.count(Analytics.id))
        .filter(Analytics.url_id == db_url.id)
        .filter(Analytics.timestamp >= since_date)
    )
    total_clicks = total_clicks_result.scalar()
    
    # Уникальные IP
    unique_ips_result = await db.execute(
        select(func.count(func.distinct(Analytics.ip_address)))
        .filter(Analytics.url_id == db_url.id)
        .filter(Analytics.timestamp >= since_date)
    )
    unique_ips = unique_ips_result.scalar()
    
    # Топ реферреры
    top_referrers_result = await db.execute(
        select(Analytics.referrer, func.count(Analytics.id).label('count'))
        .filter(Analytics.url_id == db_url.id)
        .filter(Analytics.timestamp >= since_date)
        .filter(Analytics.referrer.isnot(None))
        .group_by(Analytics.referrer)
        .order_by(func.count(Analytics.id).desc())
        .limit(10)
    )
    top_referrers = {row[0]: row[1] for row in top_referrers_result.all()}
    
    # Клики по дням
    clicks_by_day_result = await db.execute(
        select(
            func.date(Analytics.timestamp).label('date'),
            func.count(Analytics.id).label('count')
        )
        .filter(Analytics.url_id == db_url.id)
        .filter(Analytics.timestamp >= since_date)
        .group_by(func.date(Analytics.timestamp))
        .order_by(func.date(Analytics.timestamp))
    )
    clicks_by_day = {str(row[0]): row[1] for row in clicks_by_day_result.all()}
    
    return AnalyticsSummary(
        total_clicks=total_clicks,
        unique_ips=unique_ips,
        top_referrers=top_referrers,
        clicks_by_day=clicks_by_day
    )

# Обновленный endpoint для детальных кликов
@router.get("/clicks/{short_code}", response_model=List[AnalyticsClickDetail])
async def get_detailed_clicks(
    short_code: str,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получает детальную информацию о всех кликах по короткой ссылке"""
    
    # Находим URL
    result = await db.execute(select(URL).filter(URL.short_code == short_code))
    db_url = result.scalar_one_or_none()
    
    if not db_url:
        raise HTTPException(
            status_code=404,
            detail="URL not found"
        )
    
    # Получаем все клики по этой ссылке
    result = await db.execute(
        select(Analytics)
        .filter(Analytics.url_id == db_url.id)
        .order_by(Analytics.timestamp.desc())
        .offset(skip)
        .limit(limit)
    )
    
    clicks = result.scalars().all()
    
    # Форматируем каждый клик с читаемой датой
    formatted_clicks = []
    moscow_tz = pytz.timezone('Europe/Moscow')
    
    for click in clicks:
        # Конвертируем время в московское
        if click.timestamp:
            if click.timestamp.tzinfo is None:
                utc_tz = pytz.UTC
                timestamp = utc_tz.localize(click.timestamp)
            else:
                timestamp = click.timestamp
            
            moscow_time = timestamp.astimezone(moscow_tz)
            readable_timestamp = moscow_time.strftime('%Y-%m-%d %H:%M:%S')
        else:
            readable_timestamp = None
            
        formatted_click = AnalyticsClickDetail(
            id=click.id,
            ip_address=click.ip_address,
            user_agent=click.user_agent,
            referrer=click.referrer,
            timestamp=click.timestamp,
            readable_timestamp=readable_timestamp
        )
        formatted_clicks.append(formatted_click)
    
    return formatted_clicks