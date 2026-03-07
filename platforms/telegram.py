"""
Telegram 平台适配器
- 纯文本格式
- 4096 字符限制
- 特殊字符转义
"""

from typing import Dict, Any, Optional, List
import re


class TelegramAdapter:
    """Telegram 平台适配器"""
    
    MAX_MESSAGE_LENGTH = 4096
    SUPPORTS_MARKDOWN = True
    SUPPORTS_HTML = False
    
    # Telegram Markdown 特殊字符
    MD_SPECIAL_CHARS = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.parse_mode = self.config.get('parse_mode', 'markdown')  # markdown, html, none
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到 Telegram
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: Telegram API 参数
        """
        # 分割超长消息
        parts = self._split_message(content)
        
        result = {
            'parts': parts,
            'parse_mode': self.parse_mode,
            'platform': 'telegram'
        }
        
        if self.parse_mode == 'markdown':
            result['text'] = self._escape_markdown(parts[0]) if len(parts) == 1 else parts[0]
        elif self.parse_mode == 'html':
            result['text'] = self._escape_html(parts[0]) if len(parts) == 1 else parts[0]
        else:
            result['text'] = parts[0]
        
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
    
    def _escape_markdown(self, text: str) -> str:
        """转义 Markdown 特殊字符"""
        # 保留代码块
        code_blocks = []
        
        def save_code_block(match):
            code_blocks.append(match.group(0))
            return f'__CODE_BLOCK_{len(code_blocks) - 1}__'
        
        # 临时替换代码块
        text = re.sub(r'```.*?```', save_code_block, text, flags=re.DOTALL)
        text = re.sub(r'`[^`]+`', save_code_block, text)
        
        # 转义特殊字符（保留已转义的）
        for char in self.MD_SPECIAL_CHARS:
            text = re.sub(rf'(?<!\\){re.escape(char)}', f'\\{char}', text)
        
        # 恢复代码块
        for i, block in enumerate(code_blocks):
            text = text.replace(f'__CODE_BLOCK_{i}__', block)
        
        return text
    
    def _escape_html(self, text: str) -> str:
        """转义 HTML 特殊字符"""
        replacements = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
        }
        for char, escape in replacements.items():
            text = text.replace(char, escape)
        return text
    
    def format_link(self, text: str, url: str) -> str:
        """格式化链接"""
        if self.parse_mode == 'markdown':
            return f'[{text}]({url})'
        elif self.parse_mode == 'html':
            return f'<a href="{url}">{text}</a>'
        else:
            return f'{text}: {url}'
    
    def format_bold(self, text: str) -> str:
        """格式化粗体"""
        if self.parse_mode == 'markdown':
            return f'*{text}*'
        elif self.parse_mode == 'html':
            return f'<b>{text}</b>'
        else:
            return text
    
    def format_italic(self, text: str) -> str:
        """格式化斜体"""
        if self.parse_mode == 'markdown':
            return f'_{text}_'
        elif self.parse_mode == 'html':
            return f'<i>{text}</i>'
        else:
            return text
    
    def format_code(self, code: str, inline: bool = True) -> str:
        """格式化代码"""
        if inline:
            if self.parse_mode == 'markdown':
                return f'`{code}`'
            elif self.parse_mode == 'html':
                return f'<code>{code}</code>'
        else:
            if self.parse_mode == 'markdown':
                return f'```\n{code}\n```'
            elif self.parse_mode == 'html':
                return f'<pre>{code}</pre>'
        
        return code
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'telegram',
            'max_length': self.MAX_MESSAGE_LENGTH,
            'parse_mode': self.parse_mode,
            'supports_markdown': self.SUPPORTS_MARKDOWN,
            'supports_html': self.SUPPORTS_HTML
        }
