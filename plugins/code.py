"""
代码高亮插件 - 代码高亮、语言检测、格式转换
"""

from typing import Dict, Any, Optional, List
import re

from .base import Plugin


class CodePlugin(Plugin):
    """代码高亮插件"""
    
    name = "code"
    version = "1.0.0"
    description = "代码高亮和格式化插件"
    author = "小屁孩（御姐模式）"
    
    # 语言别名映射
    LANGUAGE_ALIASES = {
        'python': ['py', 'python3', 'python2'],
        'javascript': ['js', 'javascript', 'es6'],
        'typescript': ['ts', 'typescript'],
        'java': ['java'],
        'cpp': ['cpp', 'c++', 'cplusplus'],
        'c': ['c'],
        'go': ['go', 'golang'],
        'rust': ['rust', 'rs'],
        'ruby': ['ruby', 'rb'],
        'php': ['php'],
        'swift': ['swift'],
        'kotlin': ['kotlin', 'kt'],
        'shell': ['shell', 'bash', 'sh', 'zsh'],
        'sql': ['sql'],
        'html': ['html', 'htm'],
        'css': ['css'],
        'json': ['json'],
        'xml': ['xml'],
        'yaml': ['yaml', 'yml'],
        'markdown': ['markdown', 'md'],
        'text': ['text', 'txt', 'plain'],
    }
    
    # 语言到文件扩展名的映射
    LANGUAGE_EXTENSIONS = {v[0]: v[0] for v in LANGUAGE_ALIASES.values()}
    LANGUAGE_EXTENSIONS['python'] = 'py'
    LANGUAGE_EXTENSIONS['javascript'] = 'js'
    LANGUAGE_EXTENSIONS['typescript'] = 'ts'
    LANGUAGE_EXTENSIONS['cpp'] = 'cpp'
    LANGUAGE_EXTENSIONS['shell'] = 'sh'
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.default_language = self.config.get('default_language', 'text')
        self.show_line_numbers = self.config.get('line_numbers', False)
        self.theme = self.config.get('theme', 'default')
        self.platform = 'unknown'
    
    def pre_render(self, content: str) -> str:
        """
        渲染前处理 - 解析代码块语法
        
        支持语法:
        ```python
        def hello():
            print("Hello, World!")
        ```
        
        或
        
        {code:python}
        def hello():
            print("Hello, World!")
        {/code}
        
        Args:
            content: 原始内容
            
        Returns:
            str: 转换后的内容
        """
        if not self.enabled:
            return content
        
        # 处理 Markdown 代码块
        content = self._process_markdown_code_blocks(content)
        
        # 处理自定义代码块
        content = self._process_custom_code_blocks(content)
        
        return content
    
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
        
        # 根据平台调整代码块格式
        if self.platform == 'telegram':
            # Telegram 支持 monospace
            pass
        elif self.platform == 'wechat':
            # 微信不支持代码块，用引号替代
            content = self._convert_to_quote(content)
        elif self.platform == 'discord':
            # Discord 支持 Markdown 代码块
            pass
        
        return content
    
    def _process_markdown_code_blocks(self, content: str) -> str:
        """处理 Markdown 代码块"""
        pattern = r'```(\w*)\n(.*?)```'
        
        def replace_code(match):
            language = match.group(1) or self.default_language
            code = match.group(2).strip()
            return self._format_code_block(code, language)
        
        return re.sub(pattern, replace_code, content, flags=re.DOTALL)
    
    def _process_custom_code_blocks(self, content: str) -> str:
        """处理自定义代码块"""
        pattern = r'\{code:(\w*)\}(.*?)\{/code\}'
        
        def replace_code(match):
            language = match.group(1) or self.default_language
            code = match.group(2).strip()
            return self._format_code_block(code, language)
        
        return re.sub(pattern, replace_code, content, flags=re.DOTALL)
    
    def _format_code_block(self, code: str, language: str) -> str:
        """格式化代码块"""
        # 规范化语言名称
        language = self._normalize_language(language)
        
        # 添加行号（如果启用）
        if self.show_line_numbers:
            code = self._add_line_numbers(code)
        
        # 根据平台格式化
        if self.platform in ['discord', 'slack']:
            # Markdown 格式
            return f'```{language}\n{code}```'
        elif self.platform == 'telegram':
            # Telegram monospace
            return f'`{code}`'
        elif self.platform == 'web':
            # HTML 格式
            return self._format_html_code(code, language)
        else:
            # 纯文本
            return code
    
    def _normalize_language(self, language: str) -> str:
        """规范化语言名称"""
        language = language.lower().strip()
        
        # 检查别名
        for canonical, aliases in self.LANGUAGE_ALIASES.items():
            if language == canonical or language in aliases:
                return canonical
        
        return language
    
    def _add_line_numbers(self, code: str) -> str:
        """添加行号"""
        lines = code.split('\n')
        width = len(str(len(lines)))
        
        numbered_lines = []
        for i, line in enumerate(lines, 1):
            numbered_lines.append(f'{i:>{width}} | {line}')
        
        return '\n'.join(numbered_lines)
    
    def _format_html_code(self, code: str, language: str) -> str:
        """格式化为 HTML"""
        # 转义 HTML
        code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        return f'<pre class="code language-{language}"><code>{code}</code></pre>'
    
    def _convert_to_quote(self, content: str) -> str:
        """转换为引用格式（用于不支持代码块的平台）"""
        pattern = r'```.*?\n(.*?)```'
        
        def replace_with_quote(match):
            code = match.group(1).strip()
            lines = code.split('\n')
            return '\n'.join(f'> {line}' for line in lines)
        
        return re.sub(pattern, replace_with_quote, content, flags=re.DOTALL)
    
    def detect_language(self, code: str) -> str:
        """
        检测代码语言
        
        Args:
            code: 代码内容
            
        Returns:
            str: 检测到的语言
        """
        # 简单启发式检测
        code_lower = code.lower()
        
        if 'def ' in code and 'import ' in code:
            return 'python'
        elif 'function ' in code or 'const ' in code or 'let ' in code:
            return 'javascript'
        elif 'public class ' in code or 'public static void' in code:
            return 'java'
        elif '#include' in code and ('std::' in code or 'cout' in code):
            return 'cpp'
        elif 'func ' in code and 'var ' in code:
            return 'go'
        elif 'SELECT ' in code.upper() and 'FROM ' in code.upper():
            return 'sql'
        elif '<html' in code_lower or '<div' in code_lower:
            return 'html'
        elif '{' in code and ':' in code and '"' in code:
            return 'json'
        
        return 'text'
    
    def set_platform(self, platform: str):
        """设置目标平台"""
        self.platform = platform.lower()
    
    def set_language(self, language: str):
        """设置默认语言"""
        self.default_language = self._normalize_language(language)
    
    def toggle_line_numbers(self, show: bool):
        """切换行号显示"""
        self.show_line_numbers = show
