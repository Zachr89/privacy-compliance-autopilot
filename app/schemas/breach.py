from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class BreachResponse(BaseModel):
    id: int
    breach_name: str
    domain: Optional[str]
    breach_date: Optional[datetime]
    pwn_count: Optional[int]
    description: Optional[str]
    data_classes: List[str]
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
