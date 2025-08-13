from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.models.database import Base
from datetime import datetime

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(Integer, primary_key=True, index=True)
    url_id = Column(Integer, ForeignKey("urls.id"), nullable=False)
    ip_address = Column(String(45))
    user_agent = Column(Text)
    referrer = Column(Text)
    timestamp = Column(DateTime, default=func.now())
    
    # Связь с URL
    url = relationship("URL", back_populates="analytics")