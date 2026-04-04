from typing import List, Optional
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.sort_history import SortHistory
from app.models.advertisement import Advertisement
from app.models.department import Department
from app.core.logger import log_operation


class SortHistoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_recent(self, limit: int = 20, department_id: Optional[int] = None) -> List[SortHistory]:
        """获取最近的排序历史记录"""
        query = select(SortHistory).options(
            selectinload(SortHistory.department),
            selectinload(SortHistory.advertisement),
            selectinload(SortHistory.operator)
        ).order_by(desc(SortHistory.created_at))
        
        if department_id:
            query = query.where(SortHistory.department_id == department_id)
        
        query = query.limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def create(
        self,
        department_id: int,
        advertisement_id: int,
        advertisement_title: str,
        old_position: int,
        new_position: int,
        operator_id: int,
        operator_name: str
    ) -> SortHistory:
        """创建排序历史记录"""
        history = SortHistory(
            department_id=department_id,
            advertisement_id=advertisement_id,
            advertisement_title=advertisement_title,
            old_position=old_position,
            new_position=new_position,
            operator_id=operator_id,
            operator_name=operator_name
        )
        self.db.add(history)
        await self.db.commit()
        await self.db.refresh(history)
        
        log_operation(
            "排序变更",
            "广告管理",
            f"广告: {advertisement_title} 从第{old_position}位移到第{new_position}位",
            operator_name
        )
        
        return history
