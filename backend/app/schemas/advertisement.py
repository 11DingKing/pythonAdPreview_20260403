from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AdvertisementCreate(BaseModel):
    department_id: int = Field(..., gt=0)
    title: str = Field(..., min_length=1, max_length=200)
    image_path: str = Field(..., min_length=1, max_length=500)
    aspect_ratio: str = Field(default="16:9", pattern=r"^\d+:\d+$")
    sort_order: int = Field(default=0, ge=0)
    is_active: bool = True


class AdvertisementUpdate(BaseModel):
    department_id: Optional[int] = Field(None, gt=0)
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    image_path: Optional[str] = Field(None, min_length=1, max_length=500)
    aspect_ratio: Optional[str] = Field(None, pattern=r"^\d+:\d+$")
    sort_order: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None


class AdvertisementResponse(BaseModel):
    id: int
    department_id: int
    title: str
    image_path: str
    aspect_ratio: str
    sort_order: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    department_name: str = ""
    
    class Config:
        from_attributes = True
