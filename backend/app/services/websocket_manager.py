import json
from typing import Dict, Set
from fastapi import WebSocket

from app.core.logger import logger


class WebSocketManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        # 存储所有活跃连接 {department_id: set(websocket)}
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # 存储所有连接（不区分部门）
        self.all_connections: Set[WebSocket] = set()
    
    async def connect(self, websocket: WebSocket, department_id: int = 0):
        """建立连接"""
        await websocket.accept()
        self.all_connections.add(websocket)
        
        if department_id > 0:
            if department_id not in self.active_connections:
                self.active_connections[department_id] = set()
            self.active_connections[department_id].add(websocket)
        
        logger.info(f"WebSocket连接建立, 部门ID: {department_id}, 当前连接数: {len(self.all_connections)}")
    
    def disconnect(self, websocket: WebSocket, department_id: int = 0):
        """断开连接"""
        self.all_connections.discard(websocket)
        
        if department_id > 0 and department_id in self.active_connections:
            self.active_connections[department_id].discard(websocket)
            if not self.active_connections[department_id]:
                del self.active_connections[department_id]
        
        logger.info(f"WebSocket连接断开, 部门ID: {department_id}, 当前连接数: {len(self.all_connections)}")
    
    async def broadcast_to_department(self, department_id: int, message: dict):
        """向指定部门的所有连接广播消息"""
        if department_id in self.active_connections:
            disconnected = set()
            for connection in self.active_connections[department_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"发送消息失败: {e}")
                    disconnected.add(connection)
            
            # 清理断开的连接
            for conn in disconnected:
                self.disconnect(conn, department_id)
    
    async def broadcast_all(self, message: dict):
        """向所有连接广播消息"""
        disconnected = set()
        for connection in self.all_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"发送消息失败: {e}")
                disconnected.add(connection)
        
        # 清理断开的连接
        for conn in disconnected:
            self.all_connections.discard(conn)
    
    async def notify_config_update(self, department_id: int, config: dict):
        """通知配置更新"""
        message = {
            "type": "config_update",
            "department_id": department_id,
            "data": config
        }
        await self.broadcast_to_department(department_id, message)
        logger.info(f"配置更新通知已发送, 部门ID: {department_id}")
    
    async def notify_ads_update(self, department_id: int, ads: list):
        """通知广告列表更新"""
        message = {
            "type": "ads_update",
            "department_id": department_id,
            "data": ads
        }
        await self.broadcast_to_department(department_id, message)
        logger.info(f"广告更新通知已发送, 部门ID: {department_id}")
    
    async def notify_department_update(self):
        """通知部门列表更新"""
        message = {
            "type": "departments_update"
        }
        await self.broadcast_all(message)
        logger.info("部门更新通知已发送")


# 全局WebSocket管理器实例
ws_manager = WebSocketManager()
