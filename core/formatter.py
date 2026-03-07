"""
主格式化器 - 整合所有模块，提供统一 API，性能监控
"""

import time
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from datetime import datetime

from .parser import MessageParser, MessageMetadata
from .detector import PlatformDetector, PlatformType, PlatformInfo
from .renderer import FormatRenderer, OutputFormat, RenderOptions
from .adapter import OutputAdapter, AdapterConfig


@dataclass
class FormatResult:
    """格式化结果"""
    content: str
    format: str
    platform: str
    success: bool
    error: Optional[str] = None
    processing_time_ms: float = 0.0
    parts: List[str] = field(default_factory=list)
    metadata: Optional[MessageMetadata] = None


@dataclass
class PerformanceMetrics:
    """性能指标"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    avg_processing_time_ms: float = 0.0
    min_processing_time_ms: float = float('inf')
    max_processing_time_ms: float = 0.0
    last_request_time: Optional[datetime] = None


class MessageFormatter:
    """消息格式化器 - 主入口类"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化格式化器
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        
        # 初始化各模块
        self.parser = MessageParser()
        self.detector = PlatformDetector()
        self.renderer = FormatRenderer()
        self.adapter = OutputAdapter()
        
        # 性能指标
        self.metrics = PerformanceMetrics()
        self._processing_times: List[float] = []
        
        # 缓存（可选）
        self.cache_enabled = self.config.get('cacheEnabled', True)
        self.cache_ttl = self.config.get('cacheTTL', 60)
        self._cache: Dict[str, tuple] = {}  # key -> (result, timestamp)
    
    def format(self, message: str, 
               platform: Optional[str] = None,
               output_format: Optional[str] = None,
               options: Optional[Dict[str, Any]] = None) -> FormatResult:
        """
        格式化消息
        
        Args:
            message: 原始消息
            platform: 目标平台 (telegram/wechat/discord/slack/web/api)
            output_format: 输出格式 (text/markdown/html/json)
            options: 额外选项
            
        Returns:
            FormatResult: 格式化结果
        """
        start_time = time.perf_counter()
        
        try:
            # 检查缓存
            cache_key = self._get_cache_key(message, platform, output_format)
            if self.cache_enabled and cache_key in self._cache:
                cached_result, cached_time = self._cache[cache_key]
                if time.time() - cached_time < self.cache_ttl:
                    return cached_result
            
            # 1. 解析消息
            metadata = self.parser.parse(message)
            
            # 验证消息
            if not self.parser.validate(metadata):
                errors = self.parser.get_errors()
                return FormatResult(
                    content="",
                    format=output_format or "text",
                    platform=platform or "unknown",
                    success=False,
                    error="; ".join(errors)
                )
            
            # 2. 检测平台
            platform_type = self._detect_platform(platform)
            platform_info = self.detector.detect(platform_hint=platform)
            
            # 3. 确定输出格式
            render_format = self._determine_format(output_format, platform_type)
            
            # 4. 设置适配器
            self.adapter.set_platform(platform_type)
            
            # 5. 渲染内容（不设置长度限制，让适配器处理）
            render_options = RenderOptions(
                format=render_format,
                include_metadata=options.get('include_metadata', False) if options else False
            )
            
            rendered = self.renderer.render(metadata, render_options)
            
            # 6. 适配输出（包括长度限制）
            adapted = self.adapter.adapt(rendered)
            
            # 7. 分割消息（如果需要）
            parts = self.adapter.split_message(adapted)
            
            # 计算处理时间
            processing_time = (time.perf_counter() - start_time) * 1000
            
            # 更新指标
            self._update_metrics(True, processing_time)
            
            # 创建结果
            result = FormatResult(
                content=parts[0] if parts else adapted,
                format=render_format.value,
                platform=platform_type.value,
                success=True,
                processing_time_ms=processing_time,
                parts=parts,
                metadata=metadata
            )
            
            # 缓存结果
            if self.cache_enabled:
                self._cache[cache_key] = (result, time.time())
            
            return result
            
        except Exception as e:
            processing_time = (time.perf_counter() - start_time) * 1000
            self._update_metrics(False, processing_time)
            
            return FormatResult(
                content="",
                format=output_format or "text",
                platform=platform or "unknown",
                success=False,
                error=str(e),
                processing_time_ms=processing_time
            )
    
    def _get_cache_key(self, message: str, platform: Optional[str],
                      format: Optional[str]) -> str:
        """生成缓存键"""
        return f"{hash(message)}:{platform}:{format}"
    
    def _detect_platform(self, platform: Optional[str]) -> PlatformType:
        """检测平台类型"""
        if not platform:
            return PlatformType.UNKNOWN
        
        platform_lower = platform.lower()
        
        platform_map = {
            'telegram': PlatformType.TELEGRAM,
            'tg': PlatformType.TELEGRAM,
            'wechat': PlatformType.WECHAT,
            'wx': PlatformType.WECHAT,
            'discord': PlatformType.DISCORD,
            'slack': PlatformType.SLACK,
            'web': PlatformType.WEB,
            'api': PlatformType.API,
            'json': PlatformType.API,
        }
        
        return platform_map.get(platform_lower, PlatformType.UNKNOWN)
    
    def _determine_format(self, output_format: Optional[str],
                         platform_type: PlatformType) -> OutputFormat:
        """确定输出格式"""
        if output_format:
            format_map = {
                'text': OutputFormat.TEXT,
                'markdown': OutputFormat.MARKDOWN,
                'md': OutputFormat.MARKDOWN,
                'html': OutputFormat.HTML,
                'json': OutputFormat.JSON,
            }
            return format_map.get(output_format.lower(), OutputFormat.TEXT)
        
        # 自动选择
        return self.renderer.auto_detect_format("", platform_type)
    
    def _update_metrics(self, success: bool, processing_time: float):
        """更新性能指标"""
        self.metrics.total_requests += 1
        
        if success:
            self.metrics.successful_requests += 1
        else:
            self.metrics.failed_requests += 1
        
        self.metrics.last_request_time = datetime.now()
        self.metrics.min_processing_time_ms = min(
            self.metrics.min_processing_time_ms, 
            processing_time
        )
        self.metrics.max_processing_time_ms = max(
            self.metrics.max_processing_time_ms, 
            processing_time
        )
        
        self._processing_times.append(processing_time)
        
        # 保持最近 1000 次请求
        if len(self._processing_times) > 1000:
            self._processing_times = self._processing_times[-1000:]
        
        # 计算平均值
        self.metrics.avg_processing_time_ms = sum(self._processing_times) / len(self._processing_times)
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        return {
            'total_requests': self.metrics.total_requests,
            'successful_requests': self.metrics.successful_requests,
            'failed_requests': self.metrics.failed_requests,
            'success_rate': (
                self.metrics.successful_requests / self.metrics.total_requests * 100
                if self.metrics.total_requests > 0 else 0
            ),
            'avg_processing_time_ms': round(self.metrics.avg_processing_time_ms, 2),
            'min_processing_time_ms': round(self.metrics.min_processing_time_ms, 2),
            'max_processing_time_ms': round(self.metrics.max_processing_time_ms, 2),
            'last_request_time': self.metrics.last_request_time.isoformat() if self.metrics.last_request_time else None
        }
    
    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
    
    def register_plugin(self, plugin):
        """注册插件"""
        self.renderer.register_plugin(plugin)
    
    def get_supported_platforms(self) -> List[str]:
        """获取支持的平台列表"""
        return [pt.value for pt in PlatformType if pt != PlatformType.UNKNOWN]
    
    def get_supported_formats(self) -> List[str]:
        """获取支持的格式列表"""
        return self.renderer.get_supported_formats()
