"""
表格插件 - 表格渲染、对齐处理、边框生成
"""

from typing import Dict, Any, Optional, List, Tuple
import re

from .base import Plugin


class TablePlugin(Plugin):
    """表格插件"""
    
    name = "table"
    version = "1.0.0"
    description = "表格渲染插件"
    author = "小屁孩（御姐模式）"
    
    # 表格样式
    STYLES = {
        'ascii': {
            'top_left': '+',
            'top_right': '+',
            'bottom_left': '+',
            'bottom_right': '+',
            'horizontal': '-',
            'vertical': '|',
            'intersection': '+',
            'header_separator': '+',
        },
        'box': {
            'top_left': '┌',
            'top_right': '┐',
            'bottom_left': '└',
            'bottom_right': '┘',
            'horizontal': '─',
            'vertical': '│',
            'intersection': '┼',
            'header_separator': '├',
        },
        'double': {
            'top_left': '╔',
            'top_right': '╗',
            'bottom_left': '╚',
            'bottom_right': '╝',
            'horizontal': '═',
            'vertical': '║',
            'intersection': '╬',
            'header_separator': '╠',
        },
        'rounded': {
            'top_left': '╭',
            'top_right': '╮',
            'bottom_left': '╰',
            'bottom_right': '╯',
            'horizontal': '─',
            'vertical': '│',
            'intersection': '┼',
            'header_separator': '├',
        },
        'markdown': {
            'type': 'markdown',  # 特殊标记
        },
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.default_style = self.config.get('style', 'box')
        self.default_alignment = self.config.get('alignment', 'left')
        self.padding = self.config.get('padding', 1)
    
    def pre_render(self, content: str) -> str:
        """
        渲染前处理 - 解析表格语法
        
        支持语法:
        {table}
        header1|header2|header3
        ---|---|---
        cell1|cell2|cell3
        cell4|cell5|cell6
        {/table}
        
        Args:
            content: 原始内容
            
        Returns:
            str: 转换后的内容
        """
        if not self.enabled:
            return content
        
        # 匹配表格语法
        pattern = r'\{table\}(.*?)\{/table\}'
        
        def replace_table(match):
            table_content = match.group(1).strip()
            return self._parse_and_render(table_content)
        
        return re.sub(pattern, replace_table, content, flags=re.DOTALL)
    
    def post_render(self, content: str) -> str:
        """渲染后处理"""
        return content
    
    def _parse_and_render(self, content: str) -> str:
        """解析并渲染表格"""
        lines = content.strip().split('\n')
        
        if len(lines) < 2:
            return content
        
        # 解析表头
        headers = self._parse_row(lines[0])
        
        # 解析分隔线（可选）
        data_start = 1
        if len(lines) > 1 and self._is_separator(lines[1]):
            data_start = 2
        
        # 解析数据行
        rows = []
        for i in range(data_start, len(lines)):
            if lines[i].strip():
                rows.append(self._parse_row(lines[i]))
        
        return self.render_table(headers, rows)
    
    def _parse_row(self, row: str) -> List[str]:
        """解析行"""
        return [cell.strip() for cell in row.split('|')]
    
    def _is_separator(self, line: str) -> bool:
        """检查是否是分隔线"""
        return all(c in '-:| ' for c in line)
    
    def render_table(self, headers: List[str], rows: List[List[str]],
                    style: str = None) -> str:
        """
        渲染表格
        
        Args:
            headers: 表头
            rows: 数据行
            style: 样式名称
            
        Returns:
            str: 渲染的表格
        """
        style = style or self.default_style
        style_config = self.STYLES.get(style, self.STYLES['box'])
        
        # Markdown 特殊处理
        if style_config.get('type') == 'markdown':
            return self._render_markdown_table(headers, rows)
        
        # 计算列宽
        col_widths = self._calculate_column_widths(headers, rows)
        
        # 构建表格
        lines = []
        
        # 顶边
        lines.append(self._build_border_line(col_widths, style_config, 'top'))
        
        # 表头
        lines.append(self._build_row(headers, col_widths, style_config))
        
        # 表头分隔线
        lines.append(self._build_border_line(col_widths, style_config, 'header'))
        
        # 数据行
        for row in rows:
            # 填充空单元格
            padded_row = row + [''] * (len(headers) - len(row))
            lines.append(self._build_row(padded_row[:len(headers)], col_widths, style_config))
        
        # 底边
        lines.append(self._build_border_line(col_widths, style_config, 'bottom'))
        
        return '\n'.join(lines)
    
    def _calculate_column_widths(self, headers: List[str],
                                rows: List[List[str]]) -> List[int]:
        """计算列宽"""
        widths = [len(h) for h in headers]
        
        for row in rows:
            for i, cell in enumerate(row):
                if i < len(widths):
                    widths[i] = max(widths[i], len(cell))
        
        # 添加 padding
        return [w + self.padding * 2 for w in widths]
    
    def _build_border_line(self, widths: List[int], style: Dict,
                          position: str) -> str:
        """构建边框线"""
        if position == 'top':
            chars = [style['top_left']] + [style['horizontal'] * w for w in widths]
            separator = style['intersection']
        elif position == 'bottom':
            chars = [style['bottom_left']] + [style['horizontal'] * w for w in widths]
            separator = style['intersection']
        elif position == 'header':
            chars = [style['header_separator']] + [style['horizontal'] * w for w in widths]
            separator = style['intersection']
        else:
            return ''
        
        return separator.join(chars) + style['top_right' if position == 'top' else 'bottom_right']
    
    def _build_row(self, cells: List[str], widths: List[int],
                  style: Dict) -> str:
        """构建行"""
        parts = [style['vertical']]
        
        for cell, width in zip(cells, widths):
            padded = cell.center(width) if self.default_alignment == 'center' else cell.ljust(width)
            parts.append(padded)
            parts.append(style['vertical'])
        
        return ''.join(parts)
    
    def _render_markdown_table(self, headers: List[str],
                              rows: List[List[str]]) -> str:
        """渲染 Markdown 表格"""
        lines = []
        
        # 表头
        lines.append('| ' + ' | '.join(headers) + ' |')
        
        # 分隔线
        lines.append('| ' + ' | '.join(['---'] * len(headers)) + ' |')
        
        # 数据行
        for row in rows:
            padded_row = row + [''] * (len(headers) - len(row))
            lines.append('| ' + ' | '.join(padded_row[:len(headers)]) + ' |')
        
        return '\n'.join(lines)
    
    def set_style(self, style: str):
        """设置默认样式"""
        if style in self.STYLES:
            self.default_style = style
    
    def set_alignment(self, alignment: str):
        """设置对齐方式"""
        if alignment in ['left', 'center', 'right']:
            self.default_alignment = alignment
