from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class SortHistory(Base):
    __tablename__ = "sort_history"
    
    id = Column(Integer, primary_key=True, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    advertisement_id = Column(Integer, ForeignKey("advertisements.id"), nullable=False)
    advertisement_title = Column(String(200), nullable=False)
    old_position = Column(Integer, nullable=False)
    new_position = Column(Integer, nullable=False)
    operator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    operator_name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    department = relationship("Department")
    advertisement = relationship("Advertisement")
    operator = relationship("User")
