"""
插件基类 - 插件接口、注册、生命周期
"""

from typing import Dict, Any, Optional, List
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class PluginInfo:
    """插件信息"""
    name: str
    version: str
    description: str
    author: str
    enabled: bool = True
    priority: int = 0  # 优先级，数字越大越先执行
    config: Dict[str, Any] = field(default_factory=dict)
    created_at: Optional[datetime] = None


class Plugin(ABC):
    """插件基类"""
    
    name = "base"
    version = "1.0.0"
    description = "Base plugin"
    author = "Unknown"
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化插件
        
        Args:
            config: 插件配置
        """
        self.config = config or {}
        self.enabled = True
        self.priority = 0
        self.info = PluginInfo(
            name=self.name,
            version=self.version,
            description=self.description,
            author=self.author,
            config=self.config,
            created_at=datetime.now()
        )
    
    @abstractmethod
    def pre_render(self, content: str) -> str:
        """
        渲染前处理
        
        Args:
            content: 原始内容
            
        Returns:
            str: 处理后的内容
        """
        return content
    
    @abstractmethod
    def post_render(self, content: str) -> str:
        """
        渲染后处理
        
        Args:
            content: 渲染后的内容
            
        Returns:
            str: 处理后的内容
        """
        return content
    
    def on_load(self):
        """插件加载时调用"""
        pass
    
    def on_unload(self):
        """插件卸载时调用"""
        pass
    
    def get_info(self) -> PluginInfo:
        """获取插件信息"""
        return self.info
    
    def configure(self, config: Dict[str, Any]):
        """
        配置插件
        
        Args:
            config: 配置字典
        """
        self.config.update(config)
        self.info.config = self.config
    
    def is_enabled(self) -> bool:
        """检查是否启用"""
        return self.enabled
    
    def enable(self):
        """启用插件"""
        self.enabled = True
        self.info.enabled = True
    
    def disable(self):
        """禁用插件"""
        self.enabled = False
        self.info.enabled = False


class PluginManager:
    """插件管理器"""
    
    def __init__(self):
        self.plugins: Dict[str, Plugin] = {}
        self._loaded = False
    
    def register(self, plugin: Plugin):
        """
        注册插件
        
        Args:
            plugin: 插件实例
        """
        self.plugins[plugin.name] = plugin
        plugin.on_load()
    
    def unregister(self, plugin_name: str):
        """
        注销插件
        
        Args:
            plugin_name: 插件名称
        """
        if plugin_name in self.plugins:
            plugin = self.plugins[plugin_name]
            plugin.on_unload()
            del self.plugins[plugin_name]
    
    def get(self, plugin_name: str) -> Optional[Plugin]:
        """获取插件"""
        return self.plugins.get(plugin_name)
    
    def list_plugins(self) -> List[PluginInfo]:
        """列出所有插件"""
        return [plugin.get_info() for plugin in self.plugins.values()]
    
    def enable(self, plugin_name: str):
        """启用插件"""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].enable()
    
    def disable(self, plugin_name: str):
        """禁用插件"""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].disable()
    
    def configure(self, plugin_name: str, config: Dict[str, Any]):
        """配置插件"""
        if plugin_name in self.plugins:
            self.plugins[plugin_name].configure(config)
    
    def execute_pre_render(self, content: str) -> str:
        """
        执行所有插件的 pre_render
        
        Args:
            content: 原始内容
            
        Returns:
            str: 处理后的内容
        """
        # 按优先级排序（高的先执行）
        sorted_plugins = sorted(
            [p for p in self.plugins.values() if p.is_enabled()],
            key=lambda p: p.priority,
            reverse=True
        )
        
        result = content
        for plugin in sorted_plugins:
            try:
                result = plugin.pre_render(result)
            except Exception as e:
                print(f"Plugin {plugin.name} pre_render error: {e}")
        
        return result
    
    def execute_post_render(self, content: str) -> str:
        """
        执行所有插件的 post_render
        
        Args:
            content: 渲染后的内容
            
        Returns:
            str: 处理后的内容
        """
        # 按优先级排序（高的先执行）
        sorted_plugins = sorted(
            [p for p in self.plugins.values() if p.is_enabled()],
            key=lambda p: p.priority,
            reverse=True
        )
        
        result = content
        for plugin in sorted_plugins:
            try:
                result = plugin.post_render(result)
            except Exception as e:
                print(f"Plugin {plugin.name} post_render error: {e}")
        
        return result
    
    def load_all(self):
        """加载所有插件"""
        for plugin in self.plugins.values():
            plugin.on_load()
        self._loaded = True
    
    def unload_all(self):
        """卸载所有插件"""
        for plugin in self.plugins.values():
            plugin.on_unload()
        self._loaded = False
