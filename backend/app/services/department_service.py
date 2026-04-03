from typing import List, Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.department import Department
from app.models.advertisement import Advertisement
from app.models.play_config import PlayConfig
from app.schemas.department import DepartmentCreate, DepartmentUpdate
from app.core.logger import log_operation


class DepartmentService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_all(self, include_inactive: bool = False) -> List[Department]:
        """获取所有部门"""
        query = select(Department).order_by(Department.sort_order, Department.id)
        if not include_inactive:
            query = query.where(Department.is_active == True)
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_by_id(self, department_id: int) -> Optional[Department]:
        """根据ID获取部门"""
        result = await self.db.execute(
            select(Department).where(Department.id == department_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_code(self, code: str) -> Optional[Department]:
        """根据代码获取部门"""
        result = await self.db.execute(
            select(Department).where(Department.code == code)
        )
        return result.scalar_one_or_none()
    
    async def create(self, data: DepartmentCreate) -> Department:
        """创建部门"""
        department = Department(**data.model_dump())
        self.db.add(department)
        await self.db.commit()
        await self.db.refresh(department)
        
        # 创建默认播放配置
        play_config = PlayConfig(department_id=department.id)
        self.db.add(play_config)
        await self.db.commit()
        
        log_operation("创建部门", "部门管理", f"部门: {data.name} ({data.code})")
        return department
    
    async def update(self, department_id: int, data: DepartmentUpdate) -> Optional[Department]:
        """更新部门"""
        department = await self.get_by_id(department_id)
        if not department:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(department, key, value)
        
        await self.db.commit()
        await self.db.refresh(department)
        log_operation("更新部门", "部门管理", f"部门ID: {department_id}")
        return department
    
    async def delete(self, department_id: int) -> bool:
        """删除部门"""
        department = await self.get_by_id(department_id)
        if not department:
            return False
        
        await self.db.delete(department)
        await self.db.commit()
        log_operation("删除部门", "部门管理", f"部门ID: {department_id}")
        return True
    
    async def get_ad_count(self, department_id: int) -> int:
        """获取部门广告数量"""
        result = await self.db.execute(
            select(func.count(Advertisement.id)).where(
                Advertisement.department_id == department_id,
                Advertisement.is_active == True
            )
        )
        return result.scalar() or 0
    
    async def init_default_departments(self):
        """初始化默认部门"""
        defaults = [
            {"name": "A部门", "code": "dept_a", "sort_order": 1},
            {"name": "B部门", "code": "dept_b", "sort_order": 2},
            {"name": "C部门", "code": "dept_c", "sort_order": 3},
        ]
        
        for dept_data in defaults:
            existing = await self.get_by_code(dept_data["code"])
            if not existing:
                await self.create(DepartmentCreate(**dept_data))
