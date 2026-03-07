"""
OpenClaw Message Formatter - Core Module
核心层：输入解析、平台检测、格式渲染、输出适配
"""

from .parser import MessageParser
from .detector import PlatformDetector
from .renderer import FormatRenderer
from .adapter import OutputAdapter
from .formatter import MessageFormatter

__all__ = [
    'MessageParser',
    'PlatformDetector', 
    'FormatRenderer',
    'OutputAdapter',
    'MessageFormatter'
]
