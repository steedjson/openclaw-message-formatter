"""
OpenClaw Message Formatter - Platform Adapters
平台适配器：Telegram, WeChat, Discord, Slack, Web, API
"""

from .telegram import TelegramAdapter
from .wechat import WeChatAdapter
from .discord import DiscordAdapter
from .slack import SlackAdapter
from .web import WebAdapter
from .api import APIAdapter

__all__ = [
    'TelegramAdapter',
    'WeChatAdapter',
    'DiscordAdapter',
    'SlackAdapter',
    'WebAdapter',
    'APIAdapter'
]
