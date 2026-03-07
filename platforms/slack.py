"""
Slack 平台适配器
- Blocks 格式
- Attachment 支持
- 交互元素
"""

from typing import Dict, Any, Optional, List
from datetime import datetime


class SlackAdapter:
    """Slack 平台适配器"""
    
    MAX_MESSAGE_LENGTH = 4000
    MAX_BLOCKS = 50
    SUPPORTS_BLOCKS = True
    SUPPORTS_ATTACHMENTS = True
    SUPPORTS_INTERACTIVE = True
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.use_blocks = self.config.get('use_blocks', True)
        self.color = self.config.get('color', '#36a64f')  # 默认绿色
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到 Slack
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: Slack API 参数
        """
        # 分割超长消息
        parts = self._split_message(content)
        
        result = {
            'parts': parts,
            'text': parts[0] if parts else '',
            'platform': 'slack'
        }
        
        # 使用 Blocks 格式
        if self.use_blocks:
            result['blocks'] = self._create_blocks(content)
        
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
    
    def _create_blocks(self, content: str) -> List[Dict[str, Any]]:
        """创建 Blocks"""
        blocks = []
        
        # 添加标题
        title = self._extract_title(content)
        if title:
            blocks.append({
                'type': 'header',
                'text': {
                    'type': 'plain_text',
                    'text': title[:150]
                }
            })
        
        # 添加内容
        description = self._extract_description(content)
        if description:
            blocks.append({
                'type': 'section',
                'text': {
                    'type': 'mrkdwn',
                    'text': description[:3000]
                }
            })
        
        # 添加时间戳
        blocks.append({
            'type': 'context',
            'elements': [{
                'type': 'plain_text',
                'text': f'Generated at {datetime.now().strftime("%Y-%m-%d %H:%M")}'
            }]
        })
        
        return blocks[:self.MAX_BLOCKS]
    
    def _extract_title(self, content: str) -> Optional[str]:
        """提取标题"""
        lines = content.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('# '):
                return line[2:]
            elif line and not line.startswith('>') and not line.startswith('-'):
                return line[:150]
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
    
    def create_block(self, block_type: str, **kwargs) -> Dict[str, Any]:
        """
        创建自定义 Block
        
        Args:
            block_type: 类型 (section, divider, context, image, actions, input)
            **kwargs: 参数
            
        Returns:
            Dict: Block 对象
        """
        block = {'type': block_type}
        
        if block_type == 'section':
            block['text'] = {
                'type': kwargs.get('text_type', 'mrkdwn'),
                'text': kwargs.get('text', '')[:3000]
            }
            if 'fields' in kwargs:
                block['fields'] = [
                    {'type': 'mrkdwn', 'text': f[:2000]}
                    for f in kwargs['fields'][:10]
                ]
        
        elif block_type == 'divider':
            pass  # 无参数
        
        elif block_type == 'context':
            block['elements'] = kwargs.get('elements', [])
        
        elif block_type == 'image':
            block['image_url'] = kwargs.get('image_url', '')
            block['alt_text'] = kwargs.get('alt_text', '')[:2000]
        
        elif block_type == 'actions':
            block['elements'] = kwargs.get('elements', [])
        
        return block
    
    def create_button(self, text: str, action_id: str, value: str = None,
                     style: str = 'primary') -> Dict[str, Any]:
        """创建按钮"""
        return {
            'type': 'button',
            'text': {'type': 'plain_text', 'text': text[:75]},
            'action_id': action_id[:255],
            'value': value[:2000] if value else None,
            'style': style  # primary, danger
        }
    
    def create_select_menu(self, placeholder: str, action_id: str,
                          options: List[Dict]) -> Dict[str, Any]:
        """创建选择菜单"""
        return {
            'type': 'static_select',
            'placeholder': {'type': 'plain_text', 'text': placeholder[:150]},
            'action_id': action_id[:255],
            'options': [
                {
                    'text': {'type': 'plain_text', 'text': o['text'][:75]},
                    'value': o['value'][:75]
                }
                for o in options[:100]
            ]
        }
    
    def format_mention(self, user_id: str) -> str:
        """格式化提及"""
        return f'<@{user_id}>'
    
    def format_channel_mention(self, channel_id: str) -> str:
        """格式化频道提及"""
        return f'<#{channel_id}>'
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'slack',
            'max_length': self.MAX_MESSAGE_LENGTH,
            'max_blocks': self.MAX_BLOCKS,
            'use_blocks': self.use_blocks,
            'supports_blocks': self.SUPPORTS_BLOCKS,
            'supports_attachments': self.SUPPORTS_ATTACHMENTS,
            'supports_interactive': self.SUPPORTS_INTERACTIVE
        }
