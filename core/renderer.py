"""
格式渲染器 - 支持 Text/Markdown/HTML/JSON，自动格式选择，响应式渲染
"""

import json
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass

from .parser import MessageMetadata


class OutputFormat(Enum):
    """输出格式"""
    TEXT = "text"
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"


@dataclass
class RenderOptions:
    """渲染选项"""
    format: OutputFormat = OutputFormat.TEXT
    include_metadata: bool = False
    escape_special: bool = True
    max_length: Optional[int] = None
    preserve_whitespace: bool = True
    custom_template: Optional[str] = None


class FormatRenderer:
    """格式渲染器"""
    
    def __init__(self):
        self.current_format = OutputFormat.TEXT
        self.plugins = []
    
    def register_plugin(self, plugin):
        """注册插件"""
        self.plugins.append(plugin)
    
    def render(self, metadata: MessageMetadata, 
               options: Optional[RenderOptions] = None) -> str:
        """
        渲染消息
        
        Args:
            metadata: 消息元数据
            options: 渲染选项
            
        Returns:
            str: 渲染后的内容
        """
        if options is None:
            options = RenderOptions()
        
        self.current_format = options.format
        
        # 应用插件预处理
        content = self._apply_plugins(metadata.content, 'pre_render')
        
        # 根据格式渲染
        if options.format == OutputFormat.TEXT:
            rendered = self._render_text(content, metadata, options)
        elif options.format == OutputFormat.MARKDOWN:
            rendered = self._render_markdown(content, metadata, options)
        elif options.format == OutputFormat.HTML:
            rendered = self._render_html(content, metadata, options)
        elif options.format == OutputFormat.JSON:
            rendered = self._render_json(content, metadata, options)
        else:
            rendered = content
        
        # 应用插件后处理
        rendered = self._apply_plugins(rendered, 'post_render')
        
        # 长度限制
        if options.max_length and len(rendered) > options.max_length:
            rendered = rendered[:options.max_length - 3] + '...'
        
        return rendered
    
    def _apply_plugins(self, content: str, stage: str) -> str:
        """应用插件"""
        for plugin in self.plugins:
            if hasattr(plugin, stage):
                content = getattr(plugin, stage)(content)
        return content
    
    def _render_text(self, content: str, metadata: MessageMetadata,
                    options: RenderOptions) -> str:
        """渲染为纯文本"""
        result = []
        
        if options.include_metadata:
            if metadata.title:
                result.append(f"标题：{metadata.title}")
            if metadata.author:
                result.append(f"作者：{metadata.author}")
            if metadata.tags:
                result.append(f"标签：{', '.join(metadata.tags)}")
            if metadata.priority != 'normal':
                result.append(f"优先级：{metadata.priority}")
            result.append("")
        
        result.append(content)
        
        return '\n'.join(result)
    
    def _render_markdown(self, content: str, metadata: MessageMetadata,
                        options: RenderOptions) -> str:
        """渲染为 Markdown"""
        result = []
        
        if options.include_metadata:
            if metadata.title:
                result.append(f"# {metadata.title}")
                result.append("")
            if metadata.author:
                result.append(f"**作者**: {metadata.author}")
            if metadata.tags:
                tags_md = ' '.join([f"#{tag}" for tag in metadata.tags])
                result.append(f"**标签**: {tags_md}")
            if metadata.priority != 'normal':
                priority_icon = {'low': '🟢', 'normal': '🔵', 'high': '🟠', 'urgent': '🔴'}
                icon = priority_icon.get(metadata.priority, '🔵')
                result.append(f"**优先级**: {icon} {metadata.priority}")
            result.append("")
        
        result.append(content)
        
        return '\n'.join(result)
    
    def _render_html(self, content: str, metadata: MessageMetadata,
                    options: RenderOptions) -> str:
        """渲染为 HTML"""
        if options.include_metadata:
            meta_html = []
            if metadata.title:
                meta_html.append(f'<h2>{self._escape_html(metadata.title)}</h2>')
            if metadata.author:
                meta_html.append(f'<p><strong>作者</strong>: {self._escape_html(metadata.author)}</p>')
            if metadata.tags:
                tags_html = ' '.join([f'<span class="tag">#{tag}</span>' for tag in metadata.tags])
                meta_html.append(f'<p><strong>标签</strong>: {tags_html}</p>')
            if metadata.priority != 'normal':
                meta_html.append(f'<p><strong>优先级</strong>: {metadata.priority}</p>')
            
            content = '\n'.join(meta_html) + '\n' + content
        
        # 转换换行为 <br>
        content = content.replace('\n', '<br>\n')
        
        # 包裹在 div 中
        return f'<div class="message-content">{content}</div>'
    
    def _render_json(self, content: str, metadata: MessageMetadata,
                    options: RenderOptions) -> str:
        """渲染为 JSON"""
        data = {
            'content': content,
            'format': self.current_format.value,
            'rendered_at': None  # 可添加时间戳
        }
        
        if options.include_metadata:
            data['metadata'] = {
                'title': metadata.title,
                'author': metadata.author,
                'tags': metadata.tags,
                'priority': metadata.priority,
                'category': metadata.category
            }
        
        return json.dumps(data, ensure_ascii=False, indent=2)
    
    def _escape_html(self, text: str) -> str:
        """转义 HTML 特殊字符"""
        replacements = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#39;'
        }
        for char, escape in replacements.items():
            text = text.replace(char, escape)
        return text
    
    def auto_detect_format(self, content: str, platform_type) -> OutputFormat:
        """
        自动检测最佳格式
        
        Args:
            content: 内容
            platform_type: 平台类型
            
        Returns:
            OutputFormat: 推荐格式
        """
        # 检测内容特征
        has_code = '```' in content or '`' in content
        has_table = '|' in content and '\n' in content
        has_links = 'http://' in content or 'https://' in content
        
        # 根据平台和内容选择格式
        from .detector import PlatformType
        
        if platform_type == PlatformType.WEB:
            return OutputFormat.HTML
        elif platform_type == PlatformType.API:
            return OutputFormat.JSON
        elif platform_type in [PlatformType.DISCORD, PlatformType.SLACK]:
            return OutputFormat.MARKDOWN
        else:
            return OutputFormat.TEXT
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的格式列表"""
        return [fmt.value for fmt in OutputFormat]
