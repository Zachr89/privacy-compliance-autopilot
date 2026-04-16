from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class BreachAlert(Base):
    __tablename__ = "breach_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    breach_name = Column(String, nullable=False)
    domain = Column(String)
    breach_date = Column(DateTime)
    added_date = Column(DateTime)
    modified_date = Column(DateTime)
    pwn_count = Column(Integer)
    description = Column(Text)
    data_classes = Column(JSON)  # List of compromised data types
    is_verified = Column(Boolean)
    is_fabricated = Column(Boolean)
    is_sensitive = Column(Boolean)
    is_retired = Column(Boolean)
    is_spam_list = Column(Boolean)
    notified = Column(Boolean, default=False)
    notified_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="breaches")
