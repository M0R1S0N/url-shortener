from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class URLBase(BaseModel):
    original_url: str

class URLCreate(URLBase):
    pass  # Теперь expires_at полностью убран

class URLResponse(BaseModel):
    id: int
    original_url: str
    short_code: str
    full_short_url: str
    created_at: datetime
    expires_at: Optional[datetime] = None  # Опциональное поле
    click_count: int
    
    class Config:
        from_attributes = True