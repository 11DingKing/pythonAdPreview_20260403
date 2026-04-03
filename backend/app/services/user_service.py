from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.core.security import get_password_hash, verify_password
from app.core.logger import log_operation


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def create_user(self, username: str, password: str) -> User:
        """创建用户"""
        user = User(
            username=username,
            password_hash=get_password_hash(password)
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        log_operation("创建用户", "用户管理", f"用户名: {username}")
        return user
    
    async def authenticate(self, username: str, password: str) -> Optional[User]:
        """验证用户"""
        user = await self.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.password_hash):
            return None
        if not user.is_active:
            return None
        log_operation("用户登录", "认证", f"用户名: {username}")
        return user
    
    async def init_admin(self):
        """初始化管理员账号"""
        admin = await self.get_by_username("admin")
        if not admin:
            await self.create_user("admin", "admin123")
            log_operation("初始化管理员", "系统", "创建默认管理员账号 admin/admin123")
