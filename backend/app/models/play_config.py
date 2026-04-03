from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class PlayConfig(Base):
    __tablename__ = "play_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), unique=True, nullable=False)
    play_mode = Column(String(20), default="loop")  # loop: 循环, once: 单次, manual: 手动
    interval_seconds = Column(Integer, default=5)  # 播放间隔（秒）
    auto_play = Column(Boolean, default=True)  # 是否自动播放
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    department = relationship("Department", back_populates="play_config")
