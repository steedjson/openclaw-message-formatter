"""
Emoji 插件 - Emoji 映射、渲染、平台适配
"""

from typing import Dict, Any, Optional
import re

from .base import Plugin


class EmojiPlugin(Plugin):
    """Emoji 插件"""
    
    name = "emoji"
    version = "1.0.0"
    description = "Emoji 映射和渲染插件"
    author = "小屁孩（御姐模式）"
    
    # Emoji 映射表
    EMOJI_MAP = {
        # 优先级
        ':urgent:': '🔴',
        ':high:': '🟠',
        ':normal:': '🔵',
        ':low:': '🟢',
        
        # 状态
        ':success:': '✅',
        ':done:': '✅',
        ':error:': '❌',
        ':fail:': '❌',
        ':warning:': '⚠️',
        ':info:': 'ℹ️',
        ':pending:': '⏳',
        ':progress:': '🔄',
        
        # 任务
        ':task:': '📋',
        ':todo:': '📝',
        ':check:': '☑️',
        ':complete:': '🎉',
        
        # 时间
        ':today:': '📅',
        ':tomorrow:': '📆',
        ':clock:': '⏰',
        ':calendar:': '📆',
        
        # 用户
        ':user:': '👤',
        ':team:': '👥',
        ':admin:': '👨‍💼',
        
        # 文件
        ':file:': '📄',
        ':folder:': '📁',
        ':image:': '🖼️',
        ':link:': '🔗',
        
        # 通讯
        ':message:': '💬',
        ':email:': '📧',
        ':phone:': '📞',
        ':notification:': '🔔',
        
        # 表情
        ':happy:': '😊',
        ':sad:': '😢',
        ':angry:': '😠',
        ':love:': '❤️',
        ':star:': '⭐',
        ':fire:': '🔥',
        ':party:': '🎉',
        ':rocket:': '🚀',
        ':thumbsup:': '👍',
        ':thumbsdown:': '👎',
    }
    
    # 平台特定的 Emoji 支持
    PLATFORM_SUPPORT = {
        'telegram': True,
        'wechat': True,
        'discord': True,
        'slack': True,
        'web': True,
        'api': False,  # API 可能需要 Unicode
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.custom_map = {}
        self.platform = 'unknown'
        self.use_unicode = False
    
    def pre_render(self, content: str) -> str:
        """
        渲染前处理 - 将 :emoji: 格式转换为实际 Emoji
        
        Args:
            content: 原始内容
            
        Returns:
            str: 转换后的内容
        """
        if not self.enabled:
            return content
        
        # 合并自定义映射
        all_maps = {**self.EMOJI_MAP, **self.custom_map}
        
        result = content
        for shortcut, emoji in all_maps.items():
            result = result.replace(shortcut, emoji)
        
        return result
    
    def post_render(self, content: str) -> str:
        """
        渲染后处理 - 平台适配
        
        Args:
            content: 渲染后的内容
            
        Returns:
            str: 适配后的内容
        """
        if not self.enabled:
            return content
        
        # 如果平台不支持 Emoji，移除或替换
        if not self.PLATFORM_SUPPORT.get(self.platform, True):
            # 移除所有 Emoji
            content = self._remove_emoji(content)
        
        return content
    
    def set_platform(self, platform: str):
        """
        设置目标平台
        
        Args:
            platform: 平台名称
        """
        self.platform = platform.lower()
        self.use_unicode = not self.PLATFORM_SUPPORT.get(self.platform, True)
    
    def add_emoji(self, shortcut: str, emoji: str):
        """
        添加自定义 Emoji
        
        Args:
            shortcut: 快捷方式（如 :custom:）
            emoji: Emoji 字符
        """
        if not shortcut.startswith(':'):
            shortcut = f':{shortcut}'
        if not shortcut.endswith(':'):
            shortcut = f'{shortcut}:'
        
        self.custom_map[shortcut] = emoji
    
    def remove_emoji(self, shortcut: str):
        """移除自定义 Emoji"""
        if shortcut in self.custom_map:
            del self.custom_map[shortcut]
    
    def get_emoji(self, shortcut: str) -> Optional[str]:
        """获取 Emoji"""
        if shortcut in self.custom_map:
            return self.custom_map[shortcut]
        return self.EMOJI_MAP.get(shortcut)
    
    def list_emojis(self) -> Dict[str, str]:
        """列出所有 Emoji"""
        return {**self.EMOJI_MAP, **self.custom_map}
    
    @staticmethod
    def _remove_emoji(content: str) -> str:
        """移除 Emoji"""
        # 移除常见 Emoji Unicode 范围
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # 表情符号
            "\U0001F300-\U0001F5FF"  # 符号和象形文字
            "\U0001F680-\U0001F6FF"  # 交通和地图符号
            "\U0001F700-\U0001F77F"  # 炼金符号
            "\U0001F780-\U0001F7FF"  # 几何图形扩展
            "\U0001F800-\U0001F8FF"  # 箭头扩展
            "\U0001F900-\U0001F9FF"  # 补充符号和象形文字
            "\U0001FA00-\U0001FA6F"  # 象棋符号
            "\U0001FA70-\U0001FAFF"  # 符号和象形文字扩展-A
            "\u2600-\u26FF"  # 杂项符号
            "\u2700-\u27BF"  # 装饰符号
            "]+",
            flags=re.UNICODE
        )
        return emoji_pattern.sub('', content)
    
    def emoji_to_unicode(self, content: str) -> str:
        """将 Emoji 转换为 Unicode 转义"""
        result = []
        for char in content:
            if ord(char) > 127:
                result.append(f'\\u{ord(char):04x}')
            else:
                result.append(char)
        return ''.join(result)
