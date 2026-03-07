"""
Web 平台适配器
- HTML 格式
- 响应式设计
- 主题适配
"""

from typing import Dict, Any, Optional, List
import re
from datetime import datetime


class WebAdapter:
    """Web 平台适配器"""
    
    MAX_CONTENT_LENGTH = 100000
    SUPPORTS_HTML = True
    SUPPORTS_CSS = True
    SUPPORTS_JS = True
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.theme = self.config.get('theme', 'light')  # light, dark
        self.responsive = self.config.get('responsive', True)
        self.template = self.config.get('template', 'default')
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到 Web
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: Web 渲染参数
        """
        # 转换为 HTML
        html_content = self._convert_to_html(content)
        
        # 包装在模板中
        if self.template == 'default':
            html_content = self._wrap_in_template(html_content)
        
        return {
            'html': html_content,
            'platform': 'web',
            'theme': self.theme,
            'responsive': self.responsive
        }
    
    def _convert_to_html(self, content: str) -> str:
        """转换为 HTML"""
        html = content
        
        # 转义 HTML 特殊字符（在代码块外）
        html = self._escape_html_outside_code(html)
        
        # 转换标题
        html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        
        # 转换粗体
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        
        # 转换斜体
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)
        
        # 转换代码
        html = re.sub(r'`([^`]+)`', r'<code>\1</code>', html)
        
        # 转换代码块
        html = re.sub(r'```(\w*)\n(.+?)```', r'<pre class="code language-\1"><code>\2</code></pre>', html, flags=re.DOTALL)
        
        # 转换链接
        html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)
        
        # 转换列表
        html = re.sub(r'^[-*] (.+)$', r'<li>\1</li>', html, flags=re.MULTILINE)
        
        # 转换段落
        lines = html.split('\n')
        paragraphs = []
        current_para = []
        
        for line in lines:
            if line.strip() == '':
                if current_para:
                    para_text = ' '.join(current_para)
                    if not para_text.startswith('<'):
                        paragraphs.append(f'<p>{para_text}</p>')
                    else:
                        paragraphs.extend(current_para)
                    current_para = []
            else:
                current_para.append(line)
        
        if current_para:
            para_text = ' '.join(current_para)
            if not para_text.startswith('<'):
                paragraphs.append(f'<p>{para_text}</p>')
            else:
                paragraphs.extend(current_para)
        
        return '\n'.join(paragraphs)
    
    def _escape_html_outside_code(self, html: str) -> str:
        """转义代码块外的 HTML"""
        # 简单实现：先保护代码块
        code_blocks = []
        
        def save_code(match):
            code_blocks.append(match.group(0))
            return f'__CODE_{len(code_blocks) - 1}__'
        
        html = re.sub(r'```.*?```', save_code, html, flags=re.DOTALL)
        html = re.sub(r'<[^>]+>', save_code, html)  # 保护已有标签
        
        # 转义剩余的
        html = html.replace('&', '&amp;')
        html = html.replace('<', '&lt;')
        html = html.replace('>', '&gt;')
        
        # 恢复代码块
        for i, block in enumerate(code_blocks):
            html = html.replace(f'__CODE_{i}__', block)
        
        return html
    
    def _wrap_in_template(self, content: str) -> str:
        """包装在模板中"""
        theme_colors = {
            'light': {
                'bg': '#ffffff',
                'text': '#333333',
                'accent': '#007bff'
            },
            'dark': {
                'bg': '#1a1a2e',
                'text': '#eaeaea',
                'accent': '#00d9ff'
            }
        }
        
        colors = theme_colors.get(self.theme, theme_colors['light'])
        
        css = f'''
        <style>
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background-color: {colors['bg']};
                color: {colors['text']};
                line-height: 1.6;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
            }}
            .message-content {{
                background: rgba(128, 128, 128, 0.1);
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
            }}
            a {{ color: {colors['accent']}; }}
            code {{
                background: rgba(128, 128, 128, 0.2);
                padding: 2px 6px;
                border-radius: 4px;
                font-family: 'Courier New', monospace;
            }}
            pre {{
                background: rgba(128, 128, 128, 0.2);
                padding: 15px;
                border-radius: 8px;
                overflow-x: auto;
            }}
            @media (max-width: 600px) {{
                body {{ padding: 10px; }}
                .message-content {{ padding: 15px; }}
            }}
        </style>
        '''
        
        return f'''
        <!DOCTYPE html>
        <html lang="zh-CN">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Message</title>
            {css}
        </head>
        <body>
            <div class="message-content">
                {content}
            </div>
            <footer style="margin-top: 20px; font-size: 12px; opacity: 0.7;">
                Generated at {datetime.now().strftime('%Y-%m-%d %H:%M')}
            </footer>
        </body>
        </html>
        '''
    
    def create_notification(self, title: str, message: str,
                           type: str = 'info') -> Dict[str, Any]:
        """
        创建通知
        
        Args:
            title: 标题
            message: 消息
            type: 类型 (info, success, warning, error)
            
        Returns:
            Dict: 通知 HTML
        """
        type_colors = {
            'info': '#007bff',
            'success': '#28a745',
            'warning': '#ffc107',
            'error': '#dc3545'
        }
        
        color = type_colors.get(type, type_colors['info'])
        
        html = f'''
        <div class="notification" style="
            border-left: 4px solid {color};
            padding: 15px;
            margin: 10px 0;
            background: rgba(128, 128, 128, 0.1);
            border-radius: 4px;
        ">
            <h3 style="margin: 0 0 10px 0; color: {color};">{title}</h3>
            <p style="margin: 0;">{message}</p>
        </div>
        '''
        
        return {'html': html, 'type': type}
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'web',
            'max_length': self.MAX_CONTENT_LENGTH,
            'theme': self.theme,
            'responsive': self.responsive,
            'supports_html': self.SUPPORTS_HTML,
            'supports_css': self.SUPPORTS_CSS,
            'supports_js': self.SUPPORTS_JS
        }
