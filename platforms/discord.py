"""
Discord 平台适配器
- Markdown 格式
- Embed 支持
- Emoji 支持
"""

from typing import Dict, Any, Optional, List
from datetime import datetime


class DiscordAdapter:
    """Discord 平台适配器"""
    
    MAX_MESSAGE_LENGTH = 2000
    MAX_EMBEDS = 10
    SUPPORTS_MARKDOWN = True
    SUPPORTS_EMBEDS = True
    SUPPORTS_EMOJIS = True
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.use_embeds = self.config.get('use_embeds', True)
        self.color = self.config.get('color', 0x0099ff)  # 默认蓝色
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到 Discord
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: Discord API 参数
        """
        # 分割超长消息
        parts = self._split_message(content)
        
        result = {
            'parts': parts,
            'content': parts[0] if parts else '',
            'platform': 'discord'
        }
        
        # 如果启用 embeds 且有元数据
        if self.use_embeds:
            result['embeds'] = self._create_embed(content)
        
        return result
    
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
    
    def _create_embed(self, content: str) -> List[Dict[str, Any]]:
        """创建 Embed"""
        # 解析内容
        title = self._extract_title(content)
        description = self._extract_description(content)
        
        embed = {
            'title': title[:256] if title else '',
            'description': description[:4096] if description else content[:4096],
            'color': self.color,
            'timestamp': datetime.now().isoformat()
        }
        
        return [embed]
    
    def _extract_title(self, content: str) -> Optional[str]:
        """提取标题"""
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                return line[2:]
            elif line and not line.startswith('>') and not line.startswith('-'):
                return line[:100]
        return None
    
    def _extract_description(self, content: str) -> Optional[str]:
        """提取描述"""
        lines = content.split('\n')
        desc_lines = []
        
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                continue
            desc_lines.append(line)
        
        return '\n'.join(desc_lines) if desc_lines else None
    
    def create_embed(self, title: str = None, description: str = None,
                    fields: List[Dict] = None, image_url: str = None,
                    thumbnail_url: str = None, footer: str = None) -> Dict[str, Any]:
        """
        创建自定义 Embed
        
        Args:
            title: 标题
            description: 描述
            fields: 字段列表
            image_url: 图片 URL
            thumbnail_url: 缩略图 URL
            footer: 页脚
            
        Returns:
            Dict: Embed 对象
        """
        embed = {
            'color': self.color,
            'timestamp': datetime.now().isoformat()
        }
        
        if title:
            embed['title'] = title[:256]
        
        if description:
            embed['description'] = description[:4096]
        
        if fields:
            embed['fields'] = [
                {
                    'name': f['name'][:256],
                    'value': f['value'][:1024],
                    'inline': f.get('inline', False)
                }
                for f in fields[:25]
            ]
        
        if image_url:
            embed['image'] = {'url': image_url}
        
        if thumbnail_url:
            embed['thumbnail'] = {'url': thumbnail_url}
        
        if footer:
            embed['footer'] = {'text': footer[:2048]}
        
        return embed
    
    def format_mention(self, user_id: int) -> str:
        """格式化提及"""
        return f'<@{user_id}>'
    
    def format_role_mention(self, role_id: int) -> str:
        """格式化角色提及"""
        return f'<@&{role_id}>'
    
    def format_channel_mention(self, channel_id: int) -> str:
        """格式化频道提及"""
        return f'<#{channel_id}>'
    
    def format_emoji(self, emoji_name: str, emoji_id: int = None) -> str:
        """格式化 Emoji"""
        if emoji_id:
            return f'<:emoji_name:{emoji_id}>'
        return emoji_name
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'discord',
            'max_length': self.MAX_MESSAGE_LENGTH,
            'max_embeds': self.MAX_EMBEDS,
            'use_embeds': self.use_embeds,
            'supports_markdown': self.SUPPORTS_MARKDOWN,
            'supports_embeds': self.SUPPORTS_EMBEDS,
            'supports_emojis': self.SUPPORTS_EMOJIS
        }
