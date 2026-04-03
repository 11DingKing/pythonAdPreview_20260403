import os
import uuid
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from fastapi import UploadFile

from app.models.advertisement import Advertisement
from app.models.department import Department
from app.schemas.advertisement import AdvertisementCreate, AdvertisementUpdate
from app.core.config import settings
from app.core.logger import log_operation


class AdvertisementService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(self, department_id: Optional[int] = None, include_inactive: bool = False) -> List[Advertisement]:
        """获取所有广告"""
        query = select(Advertisement).options(
            selectinload(Advertisement.department)
        ).order_by(Advertisement.sort_order, Advertisement.id)
        
        if department_id:
            query = query.where(Advertisement.department_id == department_id)
        if not include_inactive:
            query = query.where(Advertisement.is_active == True)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_by_id(self, ad_id: int) -> Optional[Advertisement]:
        """根据ID获取广告"""
        result = await self.db.execute(
            select(Advertisement).options(
                selectinload(Advertisement.department)
            ).where(Advertisement.id == ad_id)
        )
        return result.scalar_one_or_none()
    
    async def create(self, data: AdvertisementCreate) -> Advertisement:
        """创建广告"""
        ad = Advertisement(**data.model_dump())
        self.db.add(ad)
        await self.db.commit()
        await self.db.refresh(ad)
        log_operation("创建广告", "广告管理", f"广告: {data.title}")
        return ad
    
    async def update(self, ad_id: int, data: AdvertisementUpdate) -> Optional[Advertisement]:
        """更新广告"""
        ad = await self.get_by_id(ad_id)
        if not ad:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(ad, key, value)
        
        await self.db.commit()
        await self.db.refresh(ad)
        log_operation("更新广告", "广告管理", f"广告ID: {ad_id}")
        return ad
    
    async def delete(self, ad_id: int) -> bool:
        """删除广告"""
        ad = await self.get_by_id(ad_id)
        if not ad:
            return False
        
        # 删除关联的图片文件
        if ad.image_path:
            file_path = os.path.join(settings.UPLOAD_DIR, ad.image_path.lstrip("/uploads/"))
            if os.path.exists(file_path):
                os.remove(file_path)
        
        await self.db.delete(ad)
        await self.db.commit()
        log_operation("删除广告", "广告管理", f"广告ID: {ad_id}")
        return True
    
    async def upload_image(self, file: UploadFile) -> str:
        """上传图片"""
        # 验证文件类型
        ext = file.filename.split(".")[-1].lower()
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise ValueError(f"不支持的文件类型: {ext}")
        
        # 生成唯一文件名
        filename = f"{uuid.uuid4().hex}.{ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # 保存文件
        content = await file.read()
        if len(content) > settings.MAX_FILE_SIZE:
            raise ValueError("文件大小超过限制")
        
        with open(file_path, "wb") as f:
            f.write(content)
        
        log_operation("上传图片", "广告管理", f"文件: {filename}")
        return f"/uploads/{filename}"
    
    async def get_by_department(self, department_id: int) -> List[Advertisement]:
        """获取部门的所有广告"""
        result = await self.db.execute(
            select(Advertisement).where(
                Advertisement.department_id == department_id,
                Advertisement.is_active == True
            ).order_by(Advertisement.sort_order, Advertisement.id)
        )
        return result.scalars().all()
