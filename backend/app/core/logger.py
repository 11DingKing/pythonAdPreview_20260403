import logging
import sys
from datetime import datetime

# 配置日志格式
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 创建日志器
logger = logging.getLogger("ad_preview")
logger.setLevel(logging.INFO)

# 控制台处理器
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

logger.addHandler(console_handler)


def log_operation(action: str, module: str, detail: str = "", user: str = "system"):
    """记录操作日志"""
    logger.info(f"[{module}] {action} - {detail} - 操作人: {user}")
