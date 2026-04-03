from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import create_access_token, get_current_user
from app.schemas import UserLogin, TokenResponse, UserResponse, ResponseModel
from app.services.user_service import UserService

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=ResponseModel)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    """用户登录"""
    service = UserService(db)
    user = await service.authenticate(data.username, data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    access_token = create_access_token(data={"sub": user.username, "user_id": user.id})
    
    return ResponseModel(
        data=TokenResponse(
            access_token=access_token,
            user=UserResponse.model_validate(user)
        )
    )


@router.get("/me", response_model=ResponseModel)
async def get_me(current_user: dict = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """获取当前用户信息"""
    service = UserService(db)
    user = await service.get_by_username(current_user["sub"])
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return ResponseModel(data=UserResponse.model_validate(user))


@router.post("/logout", response_model=ResponseModel)
async def logout(current_user: dict = Depends(get_current_user)):
    """退出登录"""
    return ResponseModel(message="退出成功")
