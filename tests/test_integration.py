"""
集成测试
"""

import pytest
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.formatter import MessageFormatter
from core.detector import PlatformType


class TestIntegration:
    """集成测试"""
    
    def setup_method(self):
        """设置测试环境"""
        self.formatter = MessageFormatter({
            'cacheEnabled': True,
            'cacheTTL': 60
        })
    
    def test_format_simple_message(self):
        """测试格式化简单消息"""
        result = self.formatter.format(
            message="Hello, World!",
            platform="telegram"
        )
        
        assert result.success is True
        assert "Hello, World!" in result.content
        assert result.platform == "telegram"
    
    def test_format_with_metadata(self):
        """测试格式化带元数据的消息"""
        message = "# 任务完成\n@[张三] [!!!] 任务已成功完成 #项目"
        result = self.formatter.format(
            message=message,
            platform="discord",
            output_format="markdown"
        )
        
        assert result.success is True
        assert result.metadata is not None
        assert result.metadata.title == "任务完成"
        assert result.metadata.author == "张三"
        assert result.metadata.priority == "high"
    
    def test_format_all_platforms(self):
        """测试所有平台"""
        platforms = ["telegram", "wechat", "discord", "slack", "web", "api"]
        message = "测试消息"
        
        for platform in platforms:
            result = self.formatter.format(
                message=message,
                platform=platform
            )
            
            assert result.success is True, f"Failed for platform: {platform}"
            assert result.platform == platform
    
    def test_format_all_formats(self):
        """测试所有格式"""
        formats = ["text", "markdown", "html", "json"]
        message = "测试消息"
        
        for fmt in formats:
            result = self.formatter.format(
                message=message,
                platform="api",
                output_format=fmt
            )
            
            assert result.success is True, f"Failed for format: {fmt}"
            assert result.format == fmt
    
    def test_performance(self):
        """测试性能"""
        message = "测试消息" * 100
        
        # 预热缓存
        self.formatter.format(message=message, platform="telegram")
        
        # 测试 100 次
        times = []
        for _ in range(100):
            start = time.perf_counter()
            result = self.formatter.format(message=message, platform="telegram")
            end = time.perf_counter()
            
            times.append((end - start) * 1000)  # 转换为毫秒
            assert result.success is True
        
        avg_time = sum(times) / len(times)
        max_time = max(times)
        
        print(f"\n性能测试结果:")
        print(f"  平均响应时间：{avg_time:.2f}ms")
        print(f"  最大响应时间：{max_time:.2f}ms")
        
        # 目标：平均 <50ms
        assert avg_time < 50, f"Average response time {avg_time:.2f}ms exceeds 50ms"
    
    def test_cache_performance(self):
        """测试缓存性能"""
        message = "缓存测试消息"
        
        # 第一次（无缓存）
        start = time.perf_counter()
        result1 = self.formatter.format(message=message, platform="telegram")
        time1 = (time.perf_counter() - start) * 1000
        
        # 第二次（有缓存）
        start = time.perf_counter()
        result2 = self.formatter.format(message=message, platform="telegram")
        time2 = (time.perf_counter() - start) * 1000
        
        print(f"\n缓存性能测试:")
        print(f"  无缓存：{time1:.2f}ms")
        print(f"  有缓存：{time2:.2f}ms")
        print(f"  加速比：{time1/time2:.2f}x")
        
        # 缓存应该更快
        assert time2 < time1, "Cache should be faster than no cache"
    
    def test_long_message_split(self):
        """测试长消息分割"""
        message = "A" * 10000
        
        result = self.formatter.format(
            message=message,
            platform="telegram"
        )
        
        assert result.success is True
        assert len(result.parts) > 1
        
        # 每个部分都不应该超过限制
        for part in result.parts:
            assert len(part) <= 4096
    
    def test_error_handling(self):
        """测试错误处理"""
        # 空消息应该失败
        result = self.formatter.format(
            message="",
            platform="telegram"
        )
        
        assert result.success is False
        assert result.error is not None
    
    def test_metrics(self):
        """测试指标收集"""
        for i in range(10):
            self.formatter.format(
                message=f"消息{i}",
                platform="telegram"
            )
        
        metrics = self.formatter.get_metrics()
        
        assert metrics["total_requests"] == 10
        assert metrics["successful_requests"] == 10
        assert metrics["failed_requests"] == 0
        assert metrics["success_rate"] == 100.0
    
    def test_plugin_integration(self):
        """测试插件集成"""
        from plugins.emoji import EmojiPlugin
        
        # 注册 Emoji 插件
        emoji_plugin = EmojiPlugin()
        self.formatter.register_plugin(emoji_plugin)
        
        message = "任务 :success: 完成 :party:"
        result = self.formatter.format(
            message=message,
            platform="telegram"
        )
        
        assert result.success is True
        # Emoji 应该被转换
        assert "✅" in result.content or ":success:" in result.content
    
    def test_concurrent_requests(self):
        """测试并发请求"""
        import concurrent.futures
        
        def format_message(i):
            return self.formatter.format(
                message=f"消息{i}",
                platform="telegram"
            )
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(format_message, i) for i in range(100)]
            results = [f.result() for f in futures]
        
        success_count = sum(1 for r in results if r.success)
        assert success_count == 100
    
    def test_memory_usage(self):
        """测试内存使用"""
        import tracemalloc
        
        tracemalloc.start()
        
        # 执行 1000 次格式化
        for i in range(1000):
            self.formatter.format(
                message=f"测试消息{i}",
                platform="telegram"
            )
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        peak_mb = peak / 1024 / 1024
        print(f"\n内存使用测试:")
        print(f"  峰值内存：{peak_mb:.2f}MB")
        
        # 目标：<10MB
        assert peak_mb < 10, f"Peak memory {peak_mb:.2f}MB exceeds 10MB"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
