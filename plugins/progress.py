"""
进度条插件 - 进度条生成、百分比计算、样式定制
"""

from typing import Dict, Any, Optional
import re

from .base import Plugin


class ProgressPlugin(Plugin):
    """进度条插件"""
    
    name = "progress"
    version = "1.0.0"
    description = "进度条生成插件"
    author = "小屁孩（御姐模式）"
    
    # 进度条样式
    STYLES = {
        'default': {
            'filled': '█',
            'empty': '░',
            'left': '[',
            'right': ']',
        },
        'square': {
            'filled': '■',
            'empty': '□',
            'left': '[',
            'right': ']',
        },
        'circle': {
            'filled': '●',
            'empty': '○',
            'left': '',
            'right': '',
        },
        'line': {
            'filled': '▓',
            'empty': '░',
            'left': '|',
            'right': '|',
        },
        'emoji': {
            'filled': '🟩',
            'empty': '⬜',
            'left': '',
            'right': '',
        },
        'simple': {
            'filled': '#',
            'empty': '-',
            'left': '[',
            'right': ']',
        },
    }
    
    # 百分比到 Emoji 的映射
    PERCENT_EMOJI = {
        0: '0%',
        25: '25%',
        50: '50%',
        75: '75%',
        100: '100%',
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.default_style = self.config.get('style', 'default')
        self.default_width = self.config.get('width', 20)
        self.show_percentage = self.config.get('show_percentage', True)
    
    def pre_render(self, content: str) -> str:
        """
        渲染前处理 - 解析进度条语法
        
        支持语法:
        - {progress:50} - 默认样式 50%
        - {progress:75:10} - 宽度 10 的 75%
        - {progress:80:default:20} - 80%, default 样式，宽度 20
        
        Args:
            content: 原始内容
            
        Returns:
            str: 转换后的内容
        """
        if not self.enabled:
            return content
        
        # 匹配进度条语法
        pattern = r'\{progress:([\d.]+)(?::(\w+))?(?::(\d+))?\}'
        
        def replace_progress(match):
            percent = float(match.group(1))
            style = match.group(2) or self.default_style
            width = int(match.group(3)) if match.group(3) else self.default_width
            
            return self.generate_progress_bar(percent, style, width)
        
        return re.sub(pattern, replace_progress, content)
    
    def post_render(self, content: str) -> str:
        """渲染后处理"""
        return content
    
    def generate_progress_bar(self, percent: float, style: str = None,
                             width: int = None) -> str:
        """
        生成进度条
        
        Args:
            percent: 百分比 (0-100)
            style: 样式名称
            width: 宽度
            
        Returns:
            str: 进度条字符串
        """
        style = style or self.default_style
        width = width or self.default_width
        
        # 限制百分比范围
        percent = max(0, min(100, percent))
        
        # 获取样式
        style_config = self.STYLES.get(style, self.STYLES['default'])
        
        # 计算填充和空白数量
        filled_count = int(width * percent / 100)
        empty_count = width - filled_count
        
        # 构建进度条
        bar = (
            style_config['left'] +
            style_config['filled'] * filled_count +
            style_config['empty'] * empty_count +
            style_config['right']
        )
        
        # 添加百分比
        if self.show_percentage:
            bar += f' {percent:.0f}%'
        
        return bar
    
    def generate_step_progress(self, current: int, total: int,
                               style: str = None) -> str:
        """
        生成步骤进度条
        
        Args:
            current: 当前步骤
            total: 总步骤数
            style: 样式名称
            
        Returns:
            str: 进度条字符串
        """
        percent = (current / total * 100) if total > 0 else 0
        return self.generate_progress_bar(percent, style)
    
    def generate_emoji_progress(self, percent: float) -> str:
        """
        生成 Emoji 进度指示
        
        Args:
            percent: 百分比
            
        Returns:
            str: Emoji 进度
        """
        percent = max(0, min(100, percent))
        
        if percent >= 100:
            return '✅ 完成'
        elif percent >= 75:
            return '🔶 即将完成'
        elif percent >= 50:
            return '🔷 进行中'
        elif percent >= 25:
            return '🔸 刚开始'
        else:
            return '⚪ 未开始'
    
    def set_style(self, style: str):
        """设置默认样式"""
        if style in self.STYLES:
            self.default_style = style
    
    def add_style(self, name: str, config: Dict[str, str]):
        """添加自定义样式"""
        self.STYLES[name] = config
    
    def get_styles(self) -> list:
        """获取所有可用样式"""
        return list(self.STYLES.keys())
