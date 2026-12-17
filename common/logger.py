# 日志模块
import sys
import os
from pathlib import Path
from loguru import logger as _logger
from datetime import datetime
import allure

# 确保日志目录存在
LOG_DIR = Path(__file__).parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 移除默认处理器
_logger.remove()

# 添加控制台输出
_logger.add(
    sys.stdout,
    level="INFO",
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    colorize=True
)

# 添加文件输出
log_file = LOG_DIR / f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
_logger.add(
    log_file,
    level="DEBUG",
    format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} - {message}",
    rotation="10 MB",
    retention="7 days",
    encoding="utf-8",
    enqueue=True
)


class Logger:
    """日志封装类，集成Allure步骤"""

    def __init__(self, name: str = "UI自动化测试"):
        self.logger = _logger
        self.name = name

    def info(self, message: str):
        """记录信息日志"""
        self.logger.info(message)

    def debug(self, message: str):
        """记录调试日志"""
        self.logger.debug(message)

    def warning(self, message: str):
        """记录警告日志"""
        self.logger.warning(message)

    def error(self, message: str):
        """记录错误日志"""
        self.logger.error(message)

    def critical(self, message: str):
        """记录严重错误日志"""
        self.logger.critical(message)

    def step(self, step_name: str):
        """
        创建Allure步骤，并记录日志

        Args:
            step_name: 步骤名称
        """
        return AllureStep(step_name)


class AllureStep:
    """Allure步骤上下文管理器"""

    def __init__(self, step_name: str):
        self.step_name = step_name

    def __enter__(self):
        # 创建Allure步骤
        allure.step(self.step_name)
        # 记录日志
        _logger.info(f"[STEP] {self.step_name}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            _logger.error(f"[STEP FAILED] {self.step_name} - {exc_val}")
        return False


# 全局日志实例
logger = Logger()
