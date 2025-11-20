from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ReviewOut(BaseModel):
    id: int
    contact_number: str
    user_name: str
    product_name: str
    product_review: str
    created_at: datetime

class ReviewCreate(BaseModel):
    contact_number: str
    user_name: str
    product_name: str
    product_review: Optional[str] = None
