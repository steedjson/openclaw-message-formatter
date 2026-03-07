"""
测试输出适配器
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.adapter import OutputAdapter, AdapterConfig
from core.detector import PlatformType


class TestOutputAdapter:
    """测试输出适配器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.adapter = OutputAdapter()
    
    def test_adapt_short_message(self):
        """测试适配短消息"""
        content = "短消息"
        result = self.adapter.adapt(content)
        
        assert result == content
    
    def test_adapt_long_message(self):
        """测试适配长消息 - 长度限制由 split_message 处理"""
        content = "A" * 5000
        self.adapter.set_platform(PlatformType.TELEGRAM)
        result = self.adapter.adapt(content)
        
        # adapt 不再截断，由 split_message 处理
        assert len(result) == 5000
        
        # 使用 split_message 分割
        parts = self.adapter.split_message(result)
        assert len(parts) > 1
        for part in parts:
            assert len(part) <= 4096
    
    def test_adapt_wechat_limit(self):
        """测试微信长度限制 - 由 split_message 处理"""
        content = "A" * 3000
        self.adapter.set_platform(PlatformType.WECHAT)
        result = self.adapter.adapt(content)
        
        # adapt 不再截断
        assert len(result) == 3000
        
        # 使用 split_message 分割
        parts = self.adapter.split_message(result)
        for part in parts:
            assert len(part) <= 2000
    
    def test_split_message(self):
        """测试消息分割"""
        content = "A\nB\nC\nD\nE" * 1000
        self.adapter.set_platform(PlatformType.TELEGRAM)
        parts = self.adapter.split_message(content)
        
        assert len(parts) > 1
        for part in parts:
            assert len(part) <= 4096
    
    def test_escape_markdown(self):
        """测试 Markdown 转义"""
        self.adapter.config.escape_markdown = True
        self.adapter.set_platform(PlatformType.DISCORD)
        
        content = "Hello *world* _test_"
        result = self.adapter.adapt(content)
        
        assert "\\*" in result or "\\_" in result
    
    def test_escape_html(self):
        """测试 HTML 转义"""
        self.adapter.config.escape_html = True
        self.adapter.set_platform(PlatformType.WEB)
        
        content = "<script>alert('XSS')</script>"
        result = self.adapter.adapt(content)
        
        assert "&lt;" in result
        assert "&gt;" in result
    
    def test_link_handling_full(self):
        """测试链接处理（完整）"""
        self.adapter.config.handle_links = True
        self.adapter.config.link_display = "full"
        
        content = "访问 https://example.com 查看"
        result = self.adapter.adapt(content)
        
        assert "https://example.com" in result
    
    def test_link_handling_short(self):
        """测试链接处理（缩短）"""
        self.adapter.config.handle_links = True
        self.adapter.config.link_display = "short"
        
        content = "访问 https://very-long-domain-name.example.com/path 查看"
        result = self.adapter.adapt(content)
        
        # 链接应该被缩短
        assert len(result) < len(content)
    
    def test_link_handling_hidden(self):
        """测试链接处理（隐藏）"""
        self.adapter.config.handle_links = True
        self.adapter.config.link_display = "hidden"
        
        content = "访问 https://example.com 查看"
        result = self.adapter.adapt(content)
        
        assert "[链接]" in result
        assert "https://example.com" not in result
    
    def test_smart_truncate(self):
        """测试智能截断 - 由 split_message 处理"""
        content = "这是第一句。这是第二句。这是第三句。" * 100
        self.adapter.config.max_length = 100
        result = self.adapter.adapt(content)
        
        # adapt 不再截断
        assert len(result) == len(content)
        
        # 使用 split_message 分割
        parts = self.adapter.split_message(result)
        # 应该在句子边界分割
        for part in parts:
            assert len(part) <= 100
    
    def test_get_platform_info(self):
        """测试获取平台信息"""
        self.adapter.set_platform(PlatformType.TELEGRAM)
        info = self.adapter.get_platform_info()
        
        assert info["platform"] == "telegram"
        assert info["max_length"] == 4096
    
    def test_platform_limits(self):
        """测试平台限制"""
        limits = {
            PlatformType.TELEGRAM: 4096,
            PlatformType.WECHAT: 2000,
            PlatformType.DISCORD: 2000,
            PlatformType.SLACK: 4000,
        }
        
        for platform, expected_limit in limits.items():
            adapter = OutputAdapter()
            adapter.set_platform(platform)
            assert adapter.config.max_length == expected_limit
    
    def test_split_preserves_words(self):
        """测试分割保持单词完整"""
        content = " ".join(["word"] * 1000)
        self.adapter.config.max_length = 500
        parts = self.adapter.split_message(content)
        
        # 不应该在单词中间分割
        for part in parts:
            assert not part.startswith(" ")
            assert not part.endswith(" ")
    
    def test_adapt_empty_content(self):
        """测试空内容适配"""
        result = self.adapter.adapt("")
        assert result == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
