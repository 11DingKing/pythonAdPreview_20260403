from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.play_config import PlayConfig
from app.schemas.play_config import PlayConfigUpdate
from app.core.logger import log_operation


class PlayConfigService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_department(self, department_id: int) -> Optional[PlayConfig]:
        """获取部门播放配置"""
        result = await self.db.execute(
            select(PlayConfig).where(PlayConfig.department_id == department_id)
        )
        return result.scalar_one_or_none()
    
    async def update(self, department_id: int, data: PlayConfigUpdate) -> Optional[PlayConfig]:
        """更新播放配置"""
        config = await self.get_by_department(department_id)
        if not config:
            # 如果不存在则创建
            config = PlayConfig(department_id=department_id)
            self.db.add(config)
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(config, key, value)
        
        await self.db.commit()
        await self.db.refresh(config)
        log_operation("更新播放配置", "配置管理", f"部门ID: {department_id}")
        return config
