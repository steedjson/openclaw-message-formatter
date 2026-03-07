"""
WeChat 平台适配器
- 纯文本格式
- 链接处理
- 图片支持
"""

from typing import Dict, Any, Optional, List
import re


class WeChatAdapter:
    """WeChat 平台适配器"""
    
    MAX_MESSAGE_LENGTH = 2000
    SUPPORTS_MARKDOWN = False
    SUPPORTS_HTML = False
    SUPPORTS_IMAGES = True
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.link_display = self.config.get('link_display', 'full')  # full, short, card
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到微信
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: 微信消息参数
        """
        # 处理链接
        content = self._process_links(content)
        
        # 移除不支持的格式
        content = self._remove_unsupported_formatting(content)
        
        # 分割超长消息
        parts = self._split_message(content)
        
        return {
            'parts': parts,
            'text': parts[0] if parts else '',
            'platform': 'wechat',
            'type': 'text'
        }
    
    def _process_links(self, content: str) -> str:
        """处理链接"""
        link_pattern = r'(https?://[^\s\)]+)'
        
        if self.link_display == 'short':
            def shorten_link(match):
                url = match.group(1)
                url = url.replace('https://', '').replace('http://', '')
                if len(url) > 30:
                    url = url[:27] + '...'
                return url
            
            content = re.sub(link_pattern, shorten_link, content)
        elif self.link_display == 'card':
            # 保留链接，微信会自动生成卡片
            pass
        
        return content
    
    def _remove_unsupported_formatting(self, content: str) -> str:
        """移除不支持的格式"""
        # 移除 Markdown 格式
        content = re.sub(r'\*\*(.+?)\*\*', r'\1', content)  # 粗体
        content = re.sub(r'\*(.+?)\*', r'\1', content)  # 斜体
        content = re.sub(r'__(.+?)__', r'\1', content)  # 下划线
        content = re.sub(r'~~(.+?)~~', r'\1', content)  # 删除线
        content = re.sub(r'`(.+?)`', r'\1', content)  # 代码
        content = re.sub(r'```\w*\n(.+?)```', r'\1', content, flags=re.DOTALL)  # 代码块
        
        # 移除 HTML 标签
        content = re.sub(r'<[^>]+>', '', content)
        
        return content
    
    def _split_message(self, content: str) -> List[str]:
        """分割超长消息"""
        if len(content) <= self.MAX_MESSAGE_LENGTH:
            return [content]
        
        parts = []
        current = ""
        
        for line in content.split('\n'):
            if len(current) + len(line) + 1 > self.MAX_MESSAGE_LENGTH:
                if current:
                    parts.append(current)
                current = line
            else:
                current += ('\n' if current else '') + line
        
        if current:
            parts.append(current)
        
        return parts
    
    def format_image(self, image_url: str, caption: str = None) -> Dict[str, Any]:
        """
        格式化图片消息
        
        Args:
            image_url: 图片 URL
            caption: 说明文字
            
        Returns:
            Dict: 图片消息参数
        """
        result = {
            'type': 'image',
            'image_url': image_url,
            'platform': 'wechat'
        }
        
        if caption:
            result['caption'] = caption[:self.MAX_MESSAGE_LENGTH - len(image_url) - 20]
        
        return result
    
    def format_link_card(self, title: str, description: str, url: str,
                        image_url: str = None) -> Dict[str, Any]:
        """
        格式化链接卡片
        
        Args:
            title: 标题
            description: 描述
            url: 链接 URL
            image_url: 缩略图 URL
            
        Returns:
            Dict: 链接卡片参数
        """
        return {
            'type': 'link',
            'title': title[:50] if title else '',
            'description': description[:100] if description else '',
            'url': url,
            'image_url': image_url,
            'platform': 'wechat'
        }
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'wechat',
            'max_length': self.MAX_MESSAGE_LENGTH,
            'link_display': self.link_display,
            'supports_markdown': self.SUPPORTS_MARKDOWN,
            'supports_html': self.SUPPORTS_HTML,
            'supports_images': self.SUPPORTS_IMAGES
        }
