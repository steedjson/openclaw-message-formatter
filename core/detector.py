"""
平台检测器 - 检测平台类型、能力和屏幕尺寸
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum


class PlatformType(Enum):
    """平台类型"""
    TELEGRAM = "telegram"
    WECHAT = "wechat"
    DISCORD = "discord"
    SLACK = "slack"
    WEB = "web"
    API = "api"
    UNKNOWN = "unknown"


@dataclass
class PlatformCapabilities:
    """平台能力"""
    supports_markdown: bool = False
    supports_html: bool = False
    supports_embeds: bool = False
    supports_emoji: bool = True
    supports_images: bool = False
    supports_files: bool = False
    max_message_length: int = 4096
    max_embeds: int = 0
    supports_reactions: bool = False
    supports_threads: bool = False


@dataclass
class PlatformInfo:
    """平台信息"""
    platform_type: PlatformType
    platform_name: str
    capabilities: PlatformCapabilities
    screen_width: Optional[int] = None
    screen_height: Optional[int] = None
    is_mobile: bool = False
    dark_mode: bool = False
    extra: Dict[str, Any] = field(default_factory=dict)


class PlatformDetector:
    """平台检测器"""
    
    # 平台特征
    PLATFORM_SIGNATURES = {
        'telegram': ['telegram', 'tg://', 'TelegramBot'],
        'wechat': ['wechat', 'weixin', 'wx://'],
        'discord': ['discord', 'discordapp', 'discord.com'],
        'slack': ['slack', 'slack.com', 'xoxb-'],
        'web': ['mozilla', 'chrome', 'safari', 'firefox', 'edge'],
    }
    
    # 平台默认能力
    DEFAULT_CAPABILITIES = {
        PlatformType.TELEGRAM: PlatformCapabilities(
            supports_markdown=True,
            supports_html=False,
            supports_embeds=False,
            supports_emoji=True,
            supports_images=True,
            supports_files=True,
            max_message_length=4096,
            supports_reactions=True,
            supports_threads=True
        ),
        PlatformType.WECHAT: PlatformCapabilities(
            supports_markdown=False,
            supports_html=False,
            supports_embeds=False,
            supports_emoji=True,
            supports_images=True,
            supports_files=True,
            max_message_length=2000,
            supports_reactions=False,
            supports_threads=False
        ),
        PlatformType.DISCORD: PlatformCapabilities(
            supports_markdown=True,
            supports_html=False,
            supports_embeds=True,
            supports_emoji=True,
            supports_images=True,
            supports_files=True,
            max_message_length=2000,
            max_embeds=10,
            supports_reactions=True,
            supports_threads=True
        ),
        PlatformType.SLACK: PlatformCapabilities(
            supports_markdown=True,
            supports_html=False,
            supports_embeds=True,
            supports_emoji=True,
            supports_images=True,
            supports_files=True,
            max_message_length=4000,
            max_embeds=50,
            supports_reactions=True,
            supports_threads=True
        ),
        PlatformType.WEB: PlatformCapabilities(
            supports_markdown=True,
            supports_html=True,
            supports_embeds=True,
            supports_emoji=True,
            supports_images=True,
            supports_files=True,
            max_message_length=100000,
            supports_reactions=False,
            supports_threads=False
        ),
        PlatformType.API: PlatformCapabilities(
            supports_markdown=True,
            supports_html=True,
            supports_embeds=True,
            supports_emoji=True,
            supports_images=False,
            supports_files=False,
            max_message_length=1000000,
            supports_reactions=False,
            supports_threads=False
        ),
        PlatformType.UNKNOWN: PlatformCapabilities(
            supports_markdown=False,
            supports_html=False,
            supports_embeds=False,
            supports_emoji=True,
            supports_images=False,
            supports_files=False,
            max_message_length=4096,
            supports_reactions=False,
            supports_threads=False
        ),
    }
    
    def __init__(self):
        self.detected_platform: Optional[PlatformInfo] = None
    
    def detect(self, user_agent: Optional[str] = None, 
               platform_hint: Optional[str] = None) -> PlatformInfo:
        """
        检测平台类型
        
        Args:
            user_agent: User-Agent 字符串
            platform_hint: 平台提示
            
        Returns:
            PlatformInfo: 平台信息
        """
        platform_type = self._identify_platform(user_agent, platform_hint)
        capabilities = self.DEFAULT_CAPABILITIES.get(
            platform_type, 
            self.DEFAULT_CAPABILITIES[PlatformType.UNKNOWN]
        )
        
        platform_name = platform_type.value.capitalize()
        
        self.detected_platform = PlatformInfo(
            platform_type=platform_type,
            platform_name=platform_name,
            capabilities=capabilities
        )
        
        return self.detected_platform
    
    def _identify_platform(self, user_agent: Optional[str],
                          platform_hint: Optional[str]) -> PlatformType:
        """识别平台类型"""
        # 优先使用平台提示
        if platform_hint:
            hint_lower = platform_hint.lower()
            for platform, signatures in self.PLATFORM_SIGNATURES.items():
                if any(sig in hint_lower for sig in signatures):
                    return PlatformType(platform)
        
        # 使用 User-Agent 检测
        if user_agent:
            ua_lower = user_agent.lower()
            for platform, signatures in self.PLATFORM_SIGNATURES.items():
                if any(sig in ua_lower for sig in signatures):
                    return PlatformType(platform)
        
        return PlatformType.UNKNOWN
    
    def detect_screen_size(self, user_agent: Optional[str] = None) -> tuple:
        """
        检测屏幕尺寸
        
        Returns:
            tuple: (width, height, is_mobile)
        """
        # 默认桌面尺寸
        width, height = 1920, 1080
        is_mobile = False
        
        if user_agent:
            ua_lower = user_agent.lower()
            # 移动设备特征
            mobile_keywords = ['mobile', 'android', 'iphone', 'ipad', 'windows phone']
            if any(kw in ua_lower for kw in mobile_keywords):
                is_mobile = True
                width, height = 375, 667  # 典型手机尺寸
        
        return width, height, is_mobile
    
    def get_optimal_format(self, platform_type: PlatformType) -> str:
        """
        获取平台最优格式
        
        Args:
            platform_type: 平台类型
            
        Returns:
            str: 推荐格式 (text/markdown/html/json)
        """
        if platform_type == PlatformType.WEB:
            return 'html'
        elif platform_type in [PlatformType.DISCORD, PlatformType.SLACK]:
            return 'markdown'
        elif platform_type == PlatformType.API:
            return 'json'
        else:
            return 'text'
    
    def check_capability(self, platform_type: PlatformType, 
                        capability: str) -> bool:
        """
        检查平台是否支持某项能力
        
        Args:
            platform_type: 平台类型
            capability: 能力名称
            
        Returns:
            bool: 是否支持
        """
        caps = self.DEFAULT_CAPABILITIES.get(platform_type)
        if not caps:
            return False
        
        return getattr(caps, capability, False)
    
    def get_platform_config(self, platform_type: PlatformType) -> Dict[str, Any]:
        """
        获取平台配置
        
        Args:
            platform_type: 平台类型
            
        Returns:
            Dict: 平台配置
        """
        caps = self.DEFAULT_CAPABILITIES.get(
            platform_type,
            PlatformCapabilities()
        )
        
        return {
            'type': platform_type.value,
            'max_length': caps.max_message_length,
            'supports_markdown': caps.supports_markdown,
            'supports_html': caps.supports_html,
            'supports_emoji': caps.supports_emoji,
            'recommended_format': self.get_optimal_format(platform_type)
        }
