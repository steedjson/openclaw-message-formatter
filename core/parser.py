"""
输入解析器 - 解析原始消息，提取元数据，数据验证
"""

import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class MessageMetadata:
    """消息元数据"""
    content: str
    title: Optional[str] = None
    author: Optional[str] = None
    timestamp: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)
    priority: str = "normal"  # low, normal, high, urgent
    category: Optional[str] = None
    extra: Dict[str, Any] = field(default_factory=dict)


class MessageParser:
    """消息解析器"""
    
    # 预定义的正则模式
    PATTERNS = {
        'title': re.compile(r'^#\s*(.+)$', re.MULTILINE),
        'author': re.compile(r'@\[([^\]]+)\]'),
        'priority': re.compile(r'\[(!{1,4})\]'),
        'tags': re.compile(r'#(\w+)'),
        'timestamp': re.compile(r'\[(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\]'),
    }
    
    PRIORITY_MAP = {
        '!': 'low',
        '!!': 'normal',
        '!!!': 'high',
        '!!!!': 'urgent'
    }
    
    def __init__(self):
        self.validation_errors = []
    
    def parse(self, raw_message: str) -> MessageMetadata:
        """
        解析原始消息
        
        Args:
            raw_message: 原始消息字符串
            
        Returns:
            MessageMetadata: 解析后的元数据
        """
        self.validation_errors = []
        
        # 提取标题
        title = self._extract_field(raw_message, 'title')
        
        # 提取作者
        author = self._extract_field(raw_message, 'author')
        
        # 提取优先级
        priority = self._extract_priority(raw_message)
        
        # 提取标签
        tags = self._extract_tags(raw_message)
        
        # 提取时间戳
        timestamp = self._extract_timestamp(raw_message)
        
        # 提取分类
        category = self._extract_category(raw_message)
        
        # 清理内容
        content = self._clean_content(raw_message)
        
        return MessageMetadata(
            content=content,
            title=title,
            author=author,
            timestamp=timestamp,
            tags=tags,
            priority=priority,
            category=category
        )
    
    def _extract_field(self, text: str, field_name: str) -> Optional[str]:
        """提取指定字段"""
        pattern = self.PATTERNS.get(field_name)
        if pattern:
            match = pattern.search(text)
            if match:
                return match.group(1) if match.lastindex else match.group(0)
        return None
    
    def _extract_priority(self, text: str) -> str:
        """提取优先级"""
        match = self.PATTERNS['priority'].search(text)
        if match:
            exclamation = match.group(1)
            return self.PRIORITY_MAP.get(exclamation, 'normal')
        return 'normal'
    
    def _extract_tags(self, text: str) -> List[str]:
        """提取标签"""
        matches = self.PATTERNS['tags'].findall(text)
        return list(set(matches))  # 去重
    
    def _extract_timestamp(self, text: str) -> Optional[datetime]:
        """提取时间戳"""
        match = self.PATTERNS['timestamp'].search(text)
        if match:
            try:
                return datetime.strptime(match.group(1), '%Y-%m-%d %H:%M')
            except ValueError:
                pass
        return None
    
    def _extract_category(self, text: str) -> Optional[str]:
        """提取分类"""
        # 查找 [分类：xxx] 或 [category:xxx]
        # 支持中文冒号和英文冒号
        match = re.search(r'\[分类\s*：\s*([^\]]+)\]', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        # 也支持英文 category:xxx
        match = re.search(r'\[category\s*:\s*([^\]]+)\]', text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
    
    def _clean_content(self, text: str) -> str:
        """清理内容，移除元数据标记"""
        cleaned = text
        
        # 移除标题行
        cleaned = re.sub(r'^#\s*.+$', '', cleaned, flags=re.MULTILINE)
        
        # 移除作者标记
        cleaned = re.sub(r'@\[[^\]]+\]', '', cleaned)
        
        # 移除优先级标记
        cleaned = re.sub(r'\[!+\]', '', cleaned)
        
        # 移除时间戳
        cleaned = re.sub(r'\[\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}\]', '', cleaned)
        
        # 移除分类标记
        cleaned = re.sub(r'\[(?:分类 |category):[^\]]+\]', '', cleaned, flags=re.IGNORECASE)
        
        # 清理多余空白
        cleaned = re.sub(r'\n\s*\n', '\n\n', cleaned)
        cleaned = cleaned.strip()
        
        return cleaned
    
    def validate(self, metadata: MessageMetadata) -> bool:
        """
        验证消息元数据
        
        Args:
            metadata: 消息元数据
            
        Returns:
            bool: 是否有效
        """
        self.validation_errors = []
        
        # 检查内容是否为空
        if not metadata.content or not metadata.content.strip():
            self.validation_errors.append("消息内容不能为空")
            return False
        
        # 检查内容长度
        if len(metadata.content) > 10000:
            self.validation_errors.append("消息内容过长（最大 10000 字符）")
            return False
        
        # 检查优先级
        if metadata.priority not in ['low', 'normal', 'high', 'urgent']:
            self.validation_errors.append(f"无效的优先级：{metadata.priority}")
            return False
        
        return len(self.validation_errors) == 0
    
    def get_errors(self) -> List[str]:
        """获取验证错误列表"""
        return self.validation_errors
