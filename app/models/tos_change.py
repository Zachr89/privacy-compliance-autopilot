from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class ToSChange(Base):
    __tablename__ = "tos_changes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_name = Column(String, nullable=False)
    change_date = Column(DateTime, nullable=False)
    previous_version = Column(Text)
    new_version = Column(Text)
    diff_summary = Column(Text)  # Human-readable summary of changes
    severity_score = Column(Float)  # 0-10 scale, higher = more concerning
    affects_privacy = Column(Boolean, default=False)
    affects_data_sharing = Column(Boolean, default=False)
    notified = Column(Boolean, default=False)
    notified_at = Column(DateTime)
    source_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="tos_changes")
