from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class ConnectedService(Base):
    __tablename__ = "connected_services"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_name = Column(String, nullable=False)  # google, meta, amazon, etc.
    service_user_id = Column(String)  # User's ID on that service
    access_token = Column(Text)  # Encrypted OAuth token
    refresh_token = Column(Text)  # Encrypted OAuth refresh token
    token_expires_at = Column(DateTime)
    scope = Column(String)
    metadata = Column(JSON)  # Additional service-specific data
    last_sync = Column(DateTime)
    connected_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="services")
