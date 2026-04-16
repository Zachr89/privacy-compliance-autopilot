from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum as PyEnum
from app.database import Base

class RequestType(PyEnum):
    GDPR = "gdpr"
    CCPA = "ccpa"

class RequestStatus(PyEnum):
    DRAFT = "draft"
    GENERATED = "generated"
    SENT = "sent"
    ACKNOWLEDGED = "acknowledged"
    COMPLETED = "completed"
    REJECTED = "rejected"

class DeletionRequest(Base):
    __tablename__ = "deletion_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_name = Column(String, nullable=False)
    request_type = Column(Enum(RequestType), nullable=False)
    status = Column(Enum(RequestStatus), default=RequestStatus.DRAFT)
    generated_letter = Column(Text)  # The actual request text
    recipient_email = Column(String)
    recipient_address = Column(Text)
    submitted_at = Column(DateTime)
    response_deadline = Column(DateTime)  # 30 days for GDPR, 45 for CCPA
    completed_at = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="deletion_requests")
