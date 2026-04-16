from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ToSChangeResponse(BaseModel):
    id: int
    service_name: str
    change_date: datetime
    diff_summary: Optional[str]
    severity_score: Optional[float]
    affects_privacy: bool
    affects_data_sharing: bool
    source_url: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
