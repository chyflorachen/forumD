# 工具函数模块
import os
import re
from pathlib import Path
from typing import Optional
from datetime import datetime


def get_project_root() -> Path:
    """
    获取项目根目录

    Returns:
        项目根目录路径
    """
    return Path(__file__).parent.parent


def get_config_path(filename: str) -> Path:
    """
    获取配置文件路径

    Args:
        filename: 文件名

    Returns:
        配置文件路径
    """
    return get_project_root() / "config" / filename


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，去除非法字符

    Args:
        filename: 原始文件名

    Returns:
        清理后的文件名
    """
    # 替换非法字符
    return re.sub(r'[<>:"/\\|?*]', '_', filename)


def format_duration(seconds: float) -> str:
    """
    格式化时长

    Args:
        seconds: 秒数

    Returns:
        格式化的时长字符串
    """
    if seconds < 60:
        return f"{seconds:.2f}秒"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}分{secs:.2f}秒"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}小时{minutes}分{secs:.2f}秒"


def ensure_dir(path: Path) -> None:
    """
    确保目录存在

    Args:
        path: 目录路径
    """
    path.mkdir(parents=True, exist_ok=True)


def get_env(key: str, default: Optional[str] = None) -> Optional[str]:
    """
    获取环境变量

    Args:
        key: 环境变量名
        default: 默认值

    Returns:
        环境变量值
    """
    return os.environ.get(key, default)
