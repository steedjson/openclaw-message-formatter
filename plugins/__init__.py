"""
OpenClaw Message Formatter - Plugins Module
插件系统：Emoji、进度条、表格、代码高亮
"""

from .base import Plugin, PluginManager
from .emoji import EmojiPlugin
from .progress import ProgressPlugin
from .table import TablePlugin
from .code import CodePlugin

__all__ = [
    'Plugin',
    'PluginManager',
    'EmojiPlugin',
    'ProgressPlugin',
    'TablePlugin',
    'CodePlugin'
]
