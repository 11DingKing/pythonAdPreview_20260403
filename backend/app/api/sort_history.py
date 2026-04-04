from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import ResponseModel, ReorderRequest
from app.services.advertisement_service import AdvertisementService
from app.services.sort_history_service import SortHistoryService
from app.services.websocket_manager import ws_manager

router = APIRouter(prefix="/api/sort-history", tags=["排序历史"])


@router.get("", response_model=ResponseModel)
async def get_sort_history(
    department_id: Optional[int] = None,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取排序历史记录"""
    service = SortHistoryService(db)
    history = await service.get_recent(limit=limit, department_id=department_id)
    
    result = []
    for item in history:
        result.append({
            "id": item.id,
            "department_id": item.department_id,
            "advertisement_id": item.advertisement_id,
            "advertisement_title": item.advertisement_title,
            "old_position": item.old_position,
            "new_position": item.new_position,
            "operator_id": item.operator_id,
            "operator_name": item.operator_name,
            "created_at": item.created_at.isoformat() if item.created_at else None
        })
    
    return ResponseModel(data=result)


@router.post("/reorder", response_model=ResponseModel)
async def reorder_advertisements(
    data: ReorderRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """重新排序广告"""
    service = AdvertisementService(db)
    
    result = await service.reorder(
        department_id=data.department_id,
        ad_ids=data.ad_ids,
        operator_id=current_user.get("id", 0),
        operator_name=current_user.get("username", "unknown")
    )
    
    # 通知前端更新
    ads = await service.get_by_department(data.department_id)
    ads_data = [{"id": a.id, "title": a.title, "image_path": a.image_path, "aspect_ratio": a.aspect_ratio} for a in ads]
    await ws_manager.notify_ads_update(data.department_id, ads_data)
    
    return ResponseModel(data=result, message="排序更新成功")
