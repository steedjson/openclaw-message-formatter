"""
Jinja 扩展 - 自定义过滤器、测试函数、全局函数
"""

from typing import Any, Dict, List, Optional
from datetime import datetime
from jinja2 import Environment


class JinjaExtensions:
    """Jinja2 扩展"""
    
    def __init__(self):
        self.filters = {}
        self.tests = {}
        self.globals = {}
        
        self._register_default_filters()
        self._register_default_tests()
        self._register_default_globals()
    
    def _register_default_filters(self):
        """注册默认过滤器"""
        self.filters = {
            'truncate': self.truncate,
            'ellipsis': self.ellipsis,
            'format_date': self.format_date,
            'format_time': self.format_time,
            'format_datetime': self.format_datetime,
            'to_json': self.to_json,
            'to_markdown': self.to_markdown,
            'escape_html': self.escape_html,
            'strip_tags': self.strip_tags,
            'word_count': self.word_count,
            'char_count': self.char_count,
            'line_count': self.line_count,
            'pluralize': self.pluralize,
            'join_with': self.join_with,
            'split_lines': self.split_lines,
            'indent': self.indent,
            'wrap_text': self.wrap_text,
            'highlight': self.highlight,
        }
    
    def _register_default_tests(self):
        """注册默认测试函数"""
        self.tests = {
            'empty': self.test_empty,
            'blank': self.test_blank,
            'present': self.test_present,
            'numeric': self.test_numeric,
            'integer': self.test_integer,
            'url': self.test_url,
            'email': self.test_email,
        }
    
    def _register_default_globals(self):
        """注册默认全局函数"""
        self.globals = {
            'now': datetime.now,
            'current_timestamp': self.current_timestamp,
            'uuid': self.generate_uuid,
        }
    
    def apply(self, env: Environment):
        """
        应用到 Jinja 环境
        
        Args:
            env: Jinja2 Environment
        """
        # 添加过滤器
        for name, func in self.filters.items():
            env.filters[name] = func
        
        # 添加测试函数
        for name, func in self.tests.items():
            env.tests[name] = func
        
        # 添加全局函数
        for name, func in self.globals.items():
            env.globals[name] = func
    
    # ========== 过滤器实现 ==========
    
    @staticmethod
    def truncate(text: str, length: int = 100, suffix: str = '...') -> str:
        """截断文本"""
        if len(text) <= length:
            return text
        return text[:length - len(suffix)] + suffix
    
    @staticmethod
    def ellipsis(text: str, length: int = 50) -> str:
        """添加省略号"""
        return JinjaExtensions.truncate(text, length, '…')
    
    @staticmethod
    def format_date(dt: datetime, format: str = '%Y-%m-%d') -> str:
        """格式化日期"""
        if isinstance(dt, datetime):
            return dt.strftime(format)
        return str(dt)
    
    @staticmethod
    def format_time(dt: datetime, format: str = '%H:%M') -> str:
        """格式化时间"""
        if isinstance(dt, datetime):
            return dt.strftime(format)
        return str(dt)
    
    @staticmethod
    def format_datetime(dt: datetime, format: str = '%Y-%m-%d %H:%M') -> str:
        """格式化日期时间"""
        if isinstance(dt, datetime):
            return dt.strftime(format)
        return str(dt)
    
    @staticmethod
    def to_json(obj: Any, indent: int = 2) -> str:
        """转换为 JSON"""
        import json
        return json.dumps(obj, ensure_ascii=False, indent=indent)
    
    @staticmethod
    def to_markdown(text: str) -> str:
        """转换为 Markdown 安全文本"""
        # 简单转义
        text = text.replace('*', '\\*')
        text = text.replace('_', '\\_')
        text = text.replace('`', '\\`')
        return text
    
    @staticmethod
    def escape_html(text: str) -> str:
        """转义 HTML"""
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
    
    @staticmethod
    def strip_tags(text: str) -> str:
        """移除 HTML 标签"""
        import re
        return re.sub(r'<[^>]+>', '', text)
    
    @staticmethod
    def word_count(text: str) -> int:
        """单词计数"""
        return len(text.split())
    
    @staticmethod
    def char_count(text: str) -> int:
        """字符计数"""
        return len(text)
    
    @staticmethod
    def line_count(text: str) -> int:
        """行数计数"""
        return len(text.splitlines())
    
    @staticmethod
    def pluralize(count: int, singular: str = '', plural: str = 's') -> str:
        """复数形式"""
        return singular if count == 1 else plural
    
    @staticmethod
    def join_with(items: List[str], separator: str = ', ') -> str:
        """用指定分隔符连接"""
        return separator.join(str(item) for item in items)
    
    @staticmethod
    def split_lines(text: str) -> List[str]:
        """分割为行"""
        return text.splitlines()
    
    @staticmethod
    def indent(text: str, spaces: int = 4) -> str:
        """缩进文本"""
        indent_str = ' ' * spaces
        return '\n'.join(indent_str + line for line in text.splitlines())
    
    @staticmethod
    def wrap_text(text: str, width: int = 80) -> str:
        """文本换行"""
        import textwrap
        return textwrap.fill(text, width=width)
    
    @staticmethod
    def highlight(text: str, keyword: str, tag: str = '**') -> str:
        """高亮关键词"""
        return text.replace(keyword, f'{tag}{keyword}{tag}')
    
    # ========== 测试函数实现 ==========
    
    @staticmethod
    def test_empty(value: Any) -> bool:
        """测试是否为空"""
        if value is None:
            return True
        if isinstance(value, (str, list, dict, tuple)):
            return len(value) == 0
        return False
    
    @staticmethod
    def test_blank(value: Any) -> bool:
        """测试是否为空白"""
        if JinjaExtensions.test_empty(value):
            return True
        if isinstance(value, str):
            return value.strip() == ''
        return False
    
    @staticmethod
    def test_present(value: Any) -> bool:
        """测试是否非空"""
        return not JinjaExtensions.test_empty(value)
    
    @staticmethod
    def test_numeric(value: Any) -> bool:
        """测试是否为数字"""
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    
    @staticmethod
    def test_integer(value: Any) -> bool:
        """测试是否为整数"""
        return isinstance(value, int) and not isinstance(value, bool)
    
    @staticmethod
    def test_url(value: str) -> bool:
        """测试是否为 URL"""
        if not isinstance(value, str):
            return False
        return value.startswith('http://') or value.startswith('https://')
    
    @staticmethod
    def test_email(value: str) -> bool:
        """测试是否为邮箱"""
        if not isinstance(value, str):
            return False
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, value))
    
    # ========== 全局函数实现 ==========
    
    @staticmethod
    def current_timestamp() -> int:
        """当前时间戳"""
        return int(datetime.now().timestamp())
    
    @staticmethod
    def generate_uuid() -> str:
        """生成 UUID"""
        import uuid
        return str(uuid.uuid4())
