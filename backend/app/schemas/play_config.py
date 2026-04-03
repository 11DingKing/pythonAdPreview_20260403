from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class PlayConfigUpdate(BaseModel):
    play_mode: Optional[str] = Field(None, pattern=r"^(loop|once|manual)$")
    interval_seconds: Optional[int] = Field(None, ge=1, le=60)
    auto_play: Optional[bool] = None


class PlayConfigResponse(BaseModel):
    id: int
    department_id: int
    play_mode: str
    interval_seconds: int
    auto_play: bool
    updated_at: datetime
    
    class Config:
        from_attributes = True
