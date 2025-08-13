from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.database import get_db
from app.models.url import URL
from app.models.analytics import Analytics
from app.schemas.url import URLCreate, URLResponse
from app.utils.helpers import generate_short_code, is_valid_url
from datetime import datetime
from urllib.parse import urljoin

router = APIRouter(prefix="/urls", tags=["urls"])

@router.post("/", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
async def create_short_url(
    url_data: URLCreate,
    db: AsyncSession = Depends(get_db),
    request: Request = None
):
    """Создает короткую ссылку"""
    
    if not is_valid_url(url_data.original_url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    # Генерируем уникальный короткий код
    max_attempts = 5
    short_code = None
    
    for _ in range(max_attempts):
        code = generate_short_code()
        # Проверяем, не существует ли уже такой код
        result = await db.execute(select(URL).filter(URL.short_code == code))
        existing_url = result.scalar_one_or_none()
        
        if not existing_url:
            short_code = code
            break
    
    if not short_code:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not generate unique short code"
        )
    
    # Создаем новую запись
    db_url = URL(
        original_url=url_data.original_url,
        short_code=short_code
    )
    
    db.add(db_url)
    await db.commit()
    await db.refresh(db_url)
    
    # Формируем полный URL короткой ссылки
    base_url = str(request.base_url)
    full_short_url = urljoin(base_url, f"api/v1/urls/{db_url.short_code}")
    
    # Возвращаем обновленный ответ
    return URLResponse(
        id=db_url.id,
        original_url=db_url.original_url,
        short_code=db_url.short_code,
        full_short_url=full_short_url,
        created_at=db_url.created_at,
        expires_at=db_url.expires_at,
        click_count=db_url.click_count
    )


@router.get("/{short_code}")
async def redirect_url(
    short_code: str, 
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """Перенаправляет по короткой ссылке и записывает аналитику"""
    
    # Находим URL по короткому коду
    result = await db.execute(select(URL).filter(URL.short_code == short_code))
    db_url = result.scalar_one_or_none()
    
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )
    
    # Проверяем срок действия
    if db_url.expires_at and db_url.expires_at < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="URL has expired"
        )
    
    # Увеличиваем счетчик кликов
    db_url.click_count += 1
    
    # Записываем аналитику
    analytics = Analytics(
        url_id=db_url.id,
        ip_address=request.client.host,
        user_agent=request.headers.get("user-agent"),
        referrer=request.headers.get("referer")
    )
    
    db.add(analytics)
    db.add(db_url)
    await db.commit()
    
    # ДЕЛАЕМ НАСТОЯЩИЙ РЕДИРЕКТ!
    return RedirectResponse(url=db_url.original_url)

@router.get("/{short_code}/info", response_model=URLResponse)
async def get_url_info(short_code: str, request: Request, db: AsyncSession = Depends(get_db)):
    """Получает информацию о короткой ссылке"""
    
    result = await db.execute(select(URL).filter(URL.short_code == short_code))
    db_url = result.scalar_one_or_none()
    
    if not db_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found"
        )
    
    # Формируем полный URL короткой ссылки
    base_url = str(request.base_url)
    full_short_url = urljoin(base_url, f"api/v1/urls/{db_url.short_code}")
    
    return URLResponse(
        id=db_url.id,
        original_url=db_url.original_url,
        short_code=db_url.short_code,
        full_short_url=full_short_url,
        created_at=db_url.created_at,
        expires_at=db_url.expires_at,
        click_count=db_url.click_count
    )