"""
输出适配器 - 长度限制、字符转义、链接处理
"""

import re
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass

from .detector import PlatformType, PlatformCapabilities


@dataclass
class AdapterConfig:
    """适配器配置"""
    max_length: int = 4096
    truncate_suffix: str = '...'
    escape_html: bool = False
    escape_markdown: bool = False
    handle_links: bool = True
    link_display: str = 'full'  # full, short, hidden


class OutputAdapter:
    """输出适配器"""
    
    # 平台长度限制
    PLATFORM_LIMITS = {
        PlatformType.TELEGRAM: 4096,
        PlatformType.WECHAT: 2000,
        PlatformType.DISCORD: 2000,
        PlatformType.SLACK: 4000,
        PlatformType.WEB: 100000,
        PlatformType.API: 1000000,
    }
    
    # Markdown 特殊字符
    MARKDOWN_SPECIAL = ['\\', '`', '*', '_', '{', '}', '[', ']', '(', ')', '#', '+', '-', '.', '!', '|']
    
    def __init__(self, config: Optional[AdapterConfig] = None):
        self.config = config or AdapterConfig()
        self.platform_type = PlatformType.UNKNOWN
    
    def set_platform(self, platform_type: PlatformType):
        """设置目标平台"""
        self.platform_type = platform_type
        if platform_type in self.PLATFORM_LIMITS:
            self.config.max_length = self.PLATFORM_LIMITS[platform_type]
    
    def adapt(self, content: str) -> str:
        """
        适配内容到目标平台
        
        Args:
            content: 原始内容
            
        Returns:
            str: 适配后的内容
        """
        result = content
        
        # 字符转义
        if self.config.escape_markdown and self._is_markdown_platform():
            result = self._escape_markdown_chars(result)
        
        if self.config.escape_html and self._is_html_platform():
            result = self._escape_html_chars(result)
        
        # 链接处理
        if self.config.handle_links:
            result = self._adapt_links(result)
        
        return result
    
    def _adapt_length(self, content: str) -> str:
        """长度适配"""
        if len(content) <= self.config.max_length:
            return content
        
        # 智能截断（尽量在句子或段落边界）
        truncate_point = self._find_truncate_point(
            content, 
            self.config.max_length - len(self.config.truncate_suffix)
        )
        
        return content[:truncate_point] + self.config.truncate_suffix
    
    def _find_truncate_point(self, content: str, max_len: int) -> int:
        """找到合适的截断点"""
        if len(content) <= max_len:
            return len(content)
        
        # 优先在段落边界截断
        last_double_newline = content.rfind('\n\n', 0, max_len)
        if last_double_newline > max_len * 0.5:
            return last_double_newline
        
        # 其次在句子边界截断
        last_period = content.rfind('.', 0, max_len)
        if last_period > max_len * 0.7:
            return last_period + 1
        
        # 最后在单词边界截断
        last_space = content.rfind(' ', 0, max_len)
        if last_space > max_len * 0.8:
            return last_space
        
        # 直接截断
        return max_len
    
    def _escape_markdown_chars(self, content: str) -> str:
        """转义 Markdown 特殊字符"""
        result = content
        
        # 转义代码块内的内容不需要处理
        # 简单处理：转义所有特殊字符
        for char in self.MARKDOWN_SPECIAL:
            result = result.replace(char, f'\\{char}')
        
        return result
    
    def _escape_html_chars(self, content: str) -> str:
        """转义 HTML 特殊字符"""
        replacements = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }
        
        result = content
        for char, escape in replacements.items():
            result = result.replace(char, escape)
        
        return result
    
    def _adapt_links(self, content: str) -> str:
        """处理链接"""
        if self.config.link_display == 'full':
            return content
        
        # 查找链接
        link_pattern = r'(https?://[^\s\)]+)'
        
        if self.config.link_display == 'short':
            # 缩短链接显示
            def shorten_link(match):
                url = match.group(1)
                # 移除协议
                url = url.replace('https://', '').replace('http://', '')
                # 截断长链接
                if len(url) > 30:
                    url = url[:27] + '...'
                return url
            
            content = re.sub(link_pattern, shorten_link, content)
        
        elif self.config.link_display == 'hidden':
            # 隐藏链接（用文本替代）
            content = re.sub(link_pattern, '[链接]', content)
        
        return content
    
    def _is_markdown_platform(self) -> bool:
        """是否是 Markdown 平台"""
        return self.platform_type in [PlatformType.DISCORD, PlatformType.SLACK]
    
    def _is_html_platform(self) -> bool:
        """是否是 HTML 平台"""
        return self.platform_type == PlatformType.WEB
    
    def split_message(self, content: str) -> List[str]:
        """
        分割超长消息
        
        Args:
            content: 原始内容
            
        Returns:
            List[str]: 分割后的消息列表
        """
        if len(content) <= self.config.max_length:
            return [content]
        
        parts = []
        current_part = ""
        
        for line in content.split('\n'):
            # 如果当前行加上现有内容超过限制
            if len(current_part) + len(line) + 1 > self.config.max_length:
                # 保存当前部分
                if current_part:
                    parts.append(current_part)
                
                # 如果单行就超过限制，需要分割该行
                if len(line) > self.config.max_length:
                    parts.extend(self._split_long_line(line))
                    current_part = ""
                else:
                    current_part = line
            else:
                current_part += ('\n' if current_part else '') + line
        
        # 添加最后一部分
        if current_part:
            parts.append(current_part)
        
        return parts
    
    def _split_long_line(self, line: str) -> List[str]:
        """分割超长行"""
        parts = []
        max_len = self.config.max_length - len(self.config.truncate_suffix)
        
        while len(line) > max_len:
            # 在单词边界分割
            split_point = line.rfind(' ', 0, max_len)
            if split_point == -1:
                split_point = max_len
            
            parts.append(line[:split_point] + self.config.truncate_suffix)
            line = line[split_point:].lstrip()
        
        if line:
            parts.append(line)
        
        return parts
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': self.platform_type.value,
            'max_length': self.config.max_length,
            'escape_markdown': self.config.escape_markdown,
            'escape_html': self.config.escape_html,
            'link_display': self.config.link_display
        }
