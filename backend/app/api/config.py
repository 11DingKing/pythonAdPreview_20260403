from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import PlayConfigUpdate, PlayConfigResponse, ResponseModel
from app.services.play_config_service import PlayConfigService
from app.services.websocket_manager import ws_manager

router = APIRouter(prefix="/api/config", tags=["播放配置"])


@router.get("/{department_id}", response_model=ResponseModel)
async def get_config(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取部门播放配置"""
    service = PlayConfigService(db)
    config = await service.get_by_department(department_id)
    
    if not config:
        # 返回默认配置
        return ResponseModel(data={
            "department_id": department_id,
            "play_mode": "loop",
            "interval_seconds": 5,
            "auto_play": True
        })
    
    return ResponseModel(data=PlayConfigResponse.model_validate(config))


@router.put("/{department_id}", response_model=ResponseModel)
async def update_config(
    department_id: int,
    data: PlayConfigUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新播放配置"""
    service = PlayConfigService(db)
    config = await service.update(department_id, data)
    
    # 通知前端更新
    config_data = {
        "play_mode": config.play_mode,
        "interval_seconds": config.interval_seconds,
        "auto_play": config.auto_play
    }
    await ws_manager.notify_config_update(department_id, config_data)
    
    return ResponseModel(data=PlayConfigResponse.model_validate(config))
