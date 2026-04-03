from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas import DepartmentCreate, DepartmentUpdate, DepartmentResponse, ResponseModel
from app.services.department_service import DepartmentService
from app.services.websocket_manager import ws_manager

router = APIRouter(prefix="/api/departments", tags=["部门管理"])


@router.get("", response_model=ResponseModel)
async def get_departments(
    include_inactive: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取部门列表"""
    service = DepartmentService(db)
    departments = await service.get_all(include_inactive)
    
    result = []
    for dept in departments:
        ad_count = await service.get_ad_count(dept.id)
        dept_data = DepartmentResponse.model_validate(dept)
        dept_data.ad_count = ad_count
        result.append(dept_data)
    
    return ResponseModel(data=result)


@router.post("", response_model=ResponseModel)
async def create_department(
    data: DepartmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建部门"""
    service = DepartmentService(db)
    
    # 检查代码是否已存在
    existing = await service.get_by_code(data.code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="部门代码已存在"
        )
    
    department = await service.create(data)
    
    # 通知前端更新
    await ws_manager.notify_department_update()
    
    return ResponseModel(data=DepartmentResponse.model_validate(department))


@router.put("/{department_id}", response_model=ResponseModel)
async def update_department(
    department_id: int,
    data: DepartmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新部门"""
    service = DepartmentService(db)
    
    # 检查代码是否已被其他部门使用
    if data.code:
        existing = await service.get_by_code(data.code)
        if existing and existing.id != department_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="部门代码已存在"
            )
    
    department = await service.update(department_id, data)
    if not department:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="部门不存在"
        )
    
    # 通知前端更新
    await ws_manager.notify_department_update()
    
    return ResponseModel(data=DepartmentResponse.model_validate(department))


@router.delete("/{department_id}", response_model=ResponseModel)
async def delete_department(
    department_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除部门"""
    service = DepartmentService(db)
    success = await service.delete(department_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="部门不存在"
        )
    
    # 通知前端更新
    await ws_manager.notify_department_update()
    
    return ResponseModel(message="删除成功")
