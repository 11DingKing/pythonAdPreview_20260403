from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import AdvertisementCreate, AdvertisementUpdate, AdvertisementResponse, ResponseModel
from app.services.advertisement_service import AdvertisementService
from app.services.websocket_manager import ws_manager

router = APIRouter(prefix="/api/advertisements", tags=["广告管理"])


@router.get("", response_model=ResponseModel)
async def get_advertisements(
    department_id: Optional[int] = None,
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取广告列表"""
    service = AdvertisementService(db)
    ads = await service.get_all(department_id, include_inactive)
    
    result = []
    for ad in ads:
        ad_data = AdvertisementResponse.model_validate(ad)
        ad_data.department_name = ad.department.name if ad.department else ""
        result.append(ad_data)
    
    return ResponseModel(data=result)


@router.post("", response_model=ResponseModel)
async def create_advertisement(
    data: AdvertisementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建广告"""
    service = AdvertisementService(db)
    ad = await service.create(data)
    
    # 通知前端更新
    ads = await service.get_by_department(data.department_id)
    ads_data = [{"id": a.id, "title": a.title, "image_path": a.image_path, "aspect_ratio": a.aspect_ratio} for a in ads]
    await ws_manager.notify_ads_update(data.department_id, ads_data)
    
    return ResponseModel(data=AdvertisementResponse.model_validate(ad))


@router.put("/{ad_id}", response_model=ResponseModel)
async def update_advertisement(
    ad_id: int,
    data: AdvertisementUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新广告"""
    service = AdvertisementService(db)
    ad = await service.update(ad_id, data)
    
    if not ad:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="广告不存在"
        )
    
    # 通知前端更新
    ads = await service.get_by_department(ad.department_id)
    ads_data = [{"id": a.id, "title": a.title, "image_path": a.image_path, "aspect_ratio": a.aspect_ratio} for a in ads]
    await ws_manager.notify_ads_update(ad.department_id, ads_data)
    
    ad_response = AdvertisementResponse.model_validate(ad)
    ad_response.department_name = ad.department.name if ad.department else ""
    return ResponseModel(data=ad_response)


@router.delete("/{ad_id}", response_model=ResponseModel)
async def delete_advertisement(
    ad_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除广告"""
    service = AdvertisementService(db)
    
    # 先获取广告信息
    ad = await service.get_by_id(ad_id)
    if not ad:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="广告不存在"
        )
    
    department_id = ad.department_id
    success = await service.delete(ad_id)
    
    # 通知前端更新
    ads = await service.get_by_department(department_id)
    ads_data = [{"id": a.id, "title": a.title, "image_path": a.image_path, "aspect_ratio": a.aspect_ratio} for a in ads]
    await ws_manager.notify_ads_update(department_id, ads_data)
    
    return ResponseModel(message="删除成功")


@router.post("/upload", response_model=ResponseModel)
async def upload_image(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """上传广告图片"""
    service = AdvertisementService(db)
    
    try:
        image_path = await service.upload_image(file)
        return ResponseModel(data={"path": image_path})
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
