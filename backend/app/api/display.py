from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db, AsyncSessionLocal
from app.schemas import ResponseModel
from app.services.department_service import DepartmentService
from app.services.advertisement_service import AdvertisementService
from app.services.play_config_service import PlayConfigService
from app.services.websocket_manager import ws_manager

router = APIRouter(prefix="/api/display", tags=["展示端"])


@router.get("/departments", response_model=ResponseModel)
async def get_display_departments(db: AsyncSession = Depends(get_db)):
    """获取可用部门列表（展示端）"""
    service = DepartmentService(db)
    departments = await service.get_all(include_inactive=False)
    
    result = []
    for dept in departments:
        ad_count = await service.get_ad_count(dept.id)
        result.append({
            "id": dept.id,
            "name": dept.name,
            "code": dept.code,
            "ad_count": ad_count
        })
    
    return ResponseModel(data=result)


@router.get("/{department_id}/ads", response_model=ResponseModel)
async def get_display_ads(department_id: int, db: AsyncSession = Depends(get_db)):
    """获取部门广告列表（展示端）"""
    ad_service = AdvertisementService(db)
    config_service = PlayConfigService(db)
    
    ads = await ad_service.get_by_department(department_id)
    config = await config_service.get_by_department(department_id)
    
    ads_data = [{
        "id": ad.id,
        "title": ad.title,
        "image_path": ad.image_path,
        "aspect_ratio": ad.aspect_ratio
    } for ad in ads]
    
    config_data = {
        "play_mode": config.play_mode if config else "loop",
        "interval_seconds": config.interval_seconds if config else 5,
        "auto_play": config.auto_play if config else True
    }
    
    return ResponseModel(data={
        "ads": ads_data,
        "config": config_data
    })


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, department_id: int = 0):
    """WebSocket连接端点"""
    await ws_manager.connect(websocket, department_id)
    
    try:
        while True:
            # 接收客户端消息
            data = await websocket.receive_json()
            
            # 处理切换部门请求
            if data.get("type") == "switch_department":
                new_dept_id = data.get("department_id", 0)
                
                # 从旧部门移除
                ws_manager.disconnect(websocket, department_id)
                
                # 添加到新部门
                if new_dept_id > 0:
                    if new_dept_id not in ws_manager.active_connections:
                        ws_manager.active_connections[new_dept_id] = set()
                    ws_manager.active_connections[new_dept_id].add(websocket)
                    ws_manager.all_connections.add(websocket)
                
                # 发送确认消息
                await websocket.send_json({
                    "type": "department_switched",
                    "department_id": new_dept_id
                })
                
                department_id = new_dept_id
            
            # 心跳响应
            elif data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, department_id)
    except Exception as e:
        ws_manager.disconnect(websocket, department_id)
