"""
测试输入解析器
"""

import pytest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.parser import MessageParser, MessageMetadata


class TestMessageParser:
    """测试消息解析器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.parser = MessageParser()
    
    def test_parse_simple_message(self):
        """测试解析简单消息"""
        message = "Hello, World!"
        metadata = self.parser.parse(message)
        
        assert metadata.content == "Hello, World!"
        assert metadata.title is None
        assert metadata.author is None
    
    def test_parse_with_title(self):
        """测试解析带标题的消息"""
        message = "# 测试标题\n\n这是内容"
        metadata = self.parser.parse(message)
        
        assert metadata.title == "测试标题"
        assert "这是内容" in metadata.content
    
    def test_parse_with_author(self):
        """测试解析带作者的消息"""
        message = "@[张三] 这是一条消息"
        metadata = self.parser.parse(message)
        
        assert metadata.author == "张三"
    
    def test_parse_with_priority(self):
        """测试解析带优先级的消息"""
        message = "[!!!] 紧急任务"
        metadata = self.parser.parse(message)
        
        assert metadata.priority == "high"
    
    def test_parse_with_tags(self):
        """测试解析带标签的消息"""
        message = "这是 #重要 的 #任务"
        metadata = self.parser.parse(message)
        
        assert "重要" in metadata.tags
        assert "任务" in metadata.tags
    
    def test_parse_with_timestamp(self):
        """测试解析带时间戳的消息"""
        message = "[2026-03-08 10:30] 定时消息"
        metadata = self.parser.parse(message)
        
        assert metadata.timestamp is not None
        assert metadata.timestamp.year == 2026
        assert metadata.timestamp.month == 3
        assert metadata.timestamp.hour == 10
        assert metadata.timestamp.minute == 30
    
    def test_parse_with_category(self):
        """测试解析带分类的消息"""
        message = "[分类：工作] 工作内容"
        metadata = self.parser.parse(message)
        
        assert metadata.category == "工作"
    
    def test_parse_complex_message(self):
        """测试解析复杂消息"""
        message = """# 项目更新

@[李四] [2026-03-08 14:00] [!!!]

[分类：项目]

项目进展顺利 #项目 #进度

- 完成模块 A
- 进行中：模块 B"""
        
        metadata = self.parser.parse(message)
        
        assert metadata.title == "项目更新"
        assert metadata.author == "李四"
        assert metadata.priority == "high"
        assert metadata.category == "项目"
        assert "项目" in metadata.tags
        assert "进度" in metadata.tags
    
    def test_validate_empty_content(self):
        """测试验证空内容"""
        metadata = MessageMetadata(content="")
        
        assert not self.parser.validate(metadata)
        assert len(self.parser.get_errors()) > 0
    
    def test_validate_valid_message(self):
        """测试验证有效消息"""
        metadata = MessageMetadata(content="这是一条有效消息")
        
        assert self.parser.validate(metadata)
        assert len(self.parser.get_errors()) == 0
    
    def test_clean_content(self):
        """测试清理内容"""
        message = "# 标题\n@[作者] [!!!] 内容"
        metadata = self.parser.parse(message)
        
        assert "#" not in metadata.content
        assert "@[" not in metadata.content
        assert "[!!!" not in metadata.content


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
