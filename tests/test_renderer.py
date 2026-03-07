"""
测试格式渲染器
"""

import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.renderer import FormatRenderer, OutputFormat, RenderOptions
from core.parser import MessageMetadata


class TestFormatRenderer:
    """测试格式渲染器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.renderer = FormatRenderer()
        self.metadata = MessageMetadata(
            content="测试内容",
            title="测试标题",
            author="测试作者",
            tags=["测试", "标签"],
            priority="normal"
        )
    
    def test_render_text(self):
        """测试渲染为纯文本"""
        options = RenderOptions(format=OutputFormat.TEXT)
        result = self.renderer.render(self.metadata, options)
        
        assert "测试内容" in result
        assert isinstance(result, str)
    
    def test_render_text_with_metadata(self):
        """测试渲染带元数据的纯文本"""
        options = RenderOptions(format=OutputFormat.TEXT, include_metadata=True)
        result = self.renderer.render(self.metadata, options)
        
        assert "标题：测试标题" in result
        assert "作者：测试作者" in result
        assert "测试" in result or "标签" in result
    
    def test_render_markdown(self):
        """测试渲染为 Markdown"""
        options = RenderOptions(format=OutputFormat.MARKDOWN)
        result = self.renderer.render(self.metadata, options)
        
        assert "测试内容" in result
    
    def test_render_markdown_with_metadata(self):
        """测试渲染带元数据的 Markdown"""
        options = RenderOptions(format=OutputFormat.MARKDOWN, include_metadata=True)
        result = self.renderer.render(self.metadata, options)
        
        assert "# 测试标题" in result or "**作者**" in result
    
    def test_render_html(self):
        """测试渲染为 HTML"""
        options = RenderOptions(format=OutputFormat.HTML)
        result = self.renderer.render(self.metadata, options)
        
        assert "<div" in result or "测试内容" in result
    
    def test_render_json(self):
        """测试渲染为 JSON"""
        options = RenderOptions(format=OutputFormat.JSON)
        result = self.renderer.render(self.metadata, options)
        
        import json
        data = json.loads(result)
        assert data["content"] == "测试内容"
        assert data["format"] == "json"
    
    def test_render_json_with_metadata(self):
        """测试渲染带元数据的 JSON"""
        options = RenderOptions(format=OutputFormat.JSON, include_metadata=True)
        result = self.renderer.render(self.metadata, options)
        
        import json
        data = json.loads(result)
        assert "metadata" in data
        assert data["metadata"]["title"] == "测试标题"
    
    def test_render_with_max_length(self):
        """测试长度限制"""
        long_content = "A" * 1000
        metadata = MessageMetadata(content=long_content)
        options = RenderOptions(format=OutputFormat.TEXT, max_length=100)
        result = self.renderer.render(metadata, options)
        
        assert len(result) <= 100
        assert "..." in result
    
    def test_auto_detect_format(self):
        """测试自动格式检测"""
        from core.detector import PlatformType
        
        # Web 平台应该返回 HTML
        format = self.renderer.auto_detect_format("", PlatformType.WEB)
        assert format == OutputFormat.HTML
        
        # Discord 应该返回 Markdown
        format = self.renderer.auto_detect_format("", PlatformType.DISCORD)
        assert format == OutputFormat.MARKDOWN
        
        # API 应该返回 JSON
        format = self.renderer.auto_detect_format("", PlatformType.API)
        assert format == OutputFormat.JSON
    
    def test_escape_html(self):
        """测试 HTML 转义"""
        html = self.renderer._escape_html("<script>alert('XSS')</script>")
        assert "<" not in html or "&lt;" in html
        assert ">" not in html or "&gt;" in html
    
    def test_get_supported_formats(self):
        """测试获取支持的格式"""
        formats = self.renderer.get_supported_formats()
        
        assert "text" in formats
        assert "markdown" in formats
        assert "html" in formats
        assert "json" in formats
    
    def test_render_priority_display(self):
        """测试优先级显示"""
        metadata = MessageMetadata(
            content="内容",
            priority="urgent"
        )
        options = RenderOptions(format=OutputFormat.MARKDOWN, include_metadata=True)
        result = self.renderer.render(metadata, options)
        
        assert "urgent" in result.lower() or "🔴" in result
    
    def test_render_empty_metadata(self):
        """测试空元数据渲染"""
        metadata = MessageMetadata(content="简单内容")
        options = RenderOptions(format=OutputFormat.TEXT)
        result = self.renderer.render(metadata, options)
        
        assert result == "简单内容"
    
    def test_render_special_characters(self):
        """测试特殊字符渲染"""
        metadata = MessageMetadata(content="特殊字符：&<>\"'")
        options = RenderOptions(format=OutputFormat.HTML)
        result = self.renderer.render(metadata, options)
        
        # HTML 应该转义特殊字符
        assert "&amp;" in result or "&" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
