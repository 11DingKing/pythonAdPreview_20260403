from datetime import datetime
from pydantic import BaseModel


class SortHistoryResponse(BaseModel):
    id: int
    department_id: int
    advertisement_id: int
    advertisement_title: str
    old_position: int
    new_position: int
    operator_id: int
    operator_name: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class SortHistoryListResponse(BaseModel):
    total: int
    items: list[SortHistoryResponse]


class ReorderRequest(BaseModel):
    department_id: int
    ad_ids: list[int]
