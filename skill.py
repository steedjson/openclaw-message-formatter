"""
OpenClaw Message Formatter Skill
通用消息格式化 Skill - 支持 6 平台 4 格式

作者：小屁孩（御姐模式）
版本：1.0.0
"""

import os
import sys
from typing import Dict, Any, Optional

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# OpenClaw 配置和日志系统集成
try:
    from openclaw.config import get_skill_config_path
    from openclaw.logging import get_logger
    OPENCLAW_INTEGRATED = True
except ImportError:
    OPENCLAW_INTEGRATED = False

from core.formatter import MessageFormatter, FormatResult
from engine.template import TemplateManager
from engine.cache import CacheManager
from plugins import EmojiPlugin, ProgressPlugin, TablePlugin, CodePlugin

# 日志系统
if OPENCLAW_INTEGRATED:
    logger = get_logger('message-formatter')
else:
    import logging
    logger = logging.getLogger(__name__)


class MessageFormatterSkill:
    """OpenClaw 消息格式化 Skill"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化 Skill
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        
        # 初始化核心组件
        self.formatter = MessageFormatter(self.config.get('formatter', {}))
        self.template_manager = TemplateManager()
        self.cache = CacheManager(
            max_size=self.config.get('cache', {}).get('maxSize', 1000),
            default_ttl=self.config.get('cache', {}).get('ttl', 60)
        )
        
        # 初始化并注册插件
        self._init_plugins()
        
        # 加载配置
        self._load_config()
    
    def _init_plugins(self):
        """初始化插件"""
        plugins_config = self.config.get('plugins', {})
        
        # Emoji 插件
        if plugins_config.get('emoji', {}).get('enabled', True):
            emoji_plugin = EmojiPlugin(plugins_config.get('emoji', {}))
            self.formatter.register_plugin(emoji_plugin)
        
        # 进度条插件
        if plugins_config.get('progress', {}).get('enabled', True):
            progress_plugin = ProgressPlugin(plugins_config.get('progress', {}))
            self.formatter.register_plugin(progress_plugin)
        
        # 表格插件
        if plugins_config.get('table', {}).get('enabled', True):
            table_plugin = TablePlugin(plugins_config.get('table', {}))
            self.formatter.register_plugin(table_plugin)
        
        # 代码插件
        if plugins_config.get('code', {}).get('enabled', True):
            code_plugin = CodePlugin(plugins_config.get('code', {}))
            self.formatter.register_plugin(code_plugin)
    
    def _load_config(self):
        """加载配置（支持 OpenClaw 配置路径）"""
        # 使用 OpenClaw 配置路径（如果可用）
        if OPENCLAW_INTEGRATED:
            try:
                config_path = get_skill_config_path('message-formatter', 'default-config.json')
                logger.info(f"Using OpenClaw config path: {config_path}")
            except Exception as e:
                logger.warning(f"Failed to get OpenClaw config path: {e}, using fallback")
                config_path = os.path.join(os.path.dirname(__file__), 'config', 'default-config.json')
        else:
            config_path = os.path.join(os.path.dirname(__file__), 'config', 'default-config.json')
        
        # 加载默认配置
        if os.path.exists(config_path):
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                default_config = json.load(f)
            
            # 合并配置
            self.config = self._merge_config(self.config, default_config)
            logger.info(f"Config loaded from: {config_path}")
        else:
            logger.warning(f"Config file not found: {config_path}")
    
    def _merge_config(self, config1: Dict, config2: Dict) -> Dict:
        """合并配置"""
        result = config2.copy()
        for key, value in config1.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._merge_config(value, result[key])
            else:
                result[key] = value
        return result
    
    def format_message(self, message: str, platform: str = None,
                      output_format: str = None, options: Dict = None) -> FormatResult:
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
        return self.formatter.format(
            message=message,
            platform=platform,
            output_format=output_format,
            options=options
        )
    
    def render_template(self, template_name: str, context: Dict) -> str:
        """
        渲染模版
        
        Args:
            template_name: 模版名称
            context: 渲染上下文
            
        Returns:
            str: 渲染结果
        """
        return self.template_manager.render(template_name, context)
    
    def format_with_template(self, template_name: str, context: Dict,
                            platform: str = None, output_format: str = None) -> FormatResult:
        """
        使用模版格式化消息
        
        Args:
            template_name: 模版名称
            context: 渲染上下文
            platform: 目标平台
            output_format: 输出格式
            
        Returns:
            FormatResult: 格式化结果
        """
        # 渲染模版
        content = self.render_template(template_name, context)
        
        # 格式化
        return self.format_message(
            message=content,
            platform=platform,
            output_format=output_format
        )
    
    def list_templates(self, category: str = None, format: str = None) -> list:
        """
        列出模版
        
        Args:
            category: 分类过滤
            format: 格式过滤
            
        Returns:
            list: 模版信息列表
        """
        return self.template_manager.list_templates(category=category, format=format)
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        return self.formatter.get_metrics()
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return self.cache.get_stats()
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        self.formatter.clear_cache()
    
    def get_supported_platforms(self) -> list:
        """获取支持的平台列表"""
        return self.formatter.get_supported_platforms()
    
    def get_supported_formats(self) -> list:
        """获取支持的格式列表"""
        return self.formatter.get_supported_formats()
    
    # ========== OpenClaw 命令方法 ==========
    
    def format_message_command(self, message: str, platform: str = "telegram",
                               output_format: str = None) -> str:
        """
        OpenClaw format-message 命令
        
        Args:
            message: 要格式化的消息
            platform: 目标平台 (telegram/wechat/discord/slack/web/api)
            output_format: 输出格式 (text/markdown/html/json)
        
        Returns:
            str: 格式化后的消息内容
        
        Usage:
            openclaw message-formatter format-message "Hello" --platform telegram
        """
        logger.info(f"Formatting message for {platform}: {message[:50]}...")
        
        result = self.formatter.format(
            message=message,
            platform=platform,
            output_format=output_format
        )
        
        if result.success:
            logger.debug(f"Format successful, content length: {len(result.content)}")
            return result.content
        else:
            logger.error(f"Format failed: {result.error}")
            return f"❌ 格式化失败：{result.error}"
    
    def list_templates_command(self, category: str = None) -> str:
        """
        OpenClaw list-templates 命令
        
        Args:
            category: 分类过滤
        
        Returns:
            str: 模版列表
        
        Usage:
            openclaw message-formatter list-templates [--category <分类>]
        """
        logger.info(f"Listing templates, category: {category}")
        
        templates = self.template_manager.list_templates(category=category)
        
        if not templates:
            return "暂无模版"
        
        result = ["📋 可用模版：", ""]
        for template in templates:
            result.append(f"- {template.name} ({template.format}/{template.category})")
        
        logger.info(f"Found {len(templates)} templates")
        return "\n".join(result)
    
    def preview_template_command(self, template_name: str, **context) -> str:
        """
        OpenClaw preview-template 命令
        
        Args:
            template_name: 模版名称
            **context: 模版变量
        
        Returns:
            str: 渲染后的模版内容
        
        Usage:
            openclaw message-formatter preview-template task_complete task_name="测试"
        """
        logger.info(f"Previewing template: {template_name}, context: {context}")
        
        try:
            content = self.template_manager.render(template_name, context)
            logger.debug(f"Template rendered, length: {len(content)}")
            return content
        except Exception as e:
            logger.error(f"Template preview failed: {e}")
            return f"❌ 预览失败：{e}"


# OpenClaw 命令入口（兼容旧版本，委托给类方法）
def format_message_command(message: str, platform: str = "telegram",
                          output_format: str = None) -> str:
    """
    format-message 命令（兼容接口）
    
    用法：format-message <消息> [--platform <平台>] [--format <格式>]
    """
    return skill.format_message_command(message, platform, output_format)


def list_templates_command(category: str = None) -> str:
    """
    list-templates 命令（兼容接口）
    
    用法：list-templates [--category <分类>]
    """
    return skill.list_templates_command(category)


def preview_template_command(template_name: str, **context) -> str:
    """
    preview-template 命令（兼容接口）
    
    用法：preview-template <模版名称> [变量=值 ...]
    """
    return skill.preview_template_command(template_name, **context)


# 导出 Skill 实例
skill = MessageFormatterSkill()


# OpenClaw 入口点
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="OpenClaw Message Formatter Skill")
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # format-message 命令
    format_parser = subparsers.add_parser('format-message', help='格式化消息')
    format_parser.add_argument('message', help='消息内容')
    format_parser.add_argument('--platform', '-p', default='telegram',
                              help='目标平台')
    format_parser.add_argument('--format', '-f', default=None,
                              help='输出格式')
    
    # list-templates 命令
    list_parser = subparsers.add_parser('list-templates', help='列出模版')
    list_parser.add_argument('--category', '-c', default=None,
                            help='分类过滤')
    
    # preview-template 命令
    preview_parser = subparsers.add_parser('preview-template', help='预览模版')
    preview_parser.add_argument('template', help='模版名称')
    preview_parser.add_argument('--vars', '-v', nargs='*', default=[],
                               help='变量（key=value 格式）')
    
    args = parser.parse_args()
    
    if args.command == 'format-message':
        print(format_message_command(args.message, args.platform, args.format))
    elif args.command == 'list-templates':
        print(list_templates_command(args.category))
    elif args.command == 'preview-template':
        # 解析变量
        context = {}
        for var in args.vars:
            if '=' in var:
                key, value = var.split('=', 1)
                context[key] = value
        print(preview_template_command(args.template, **context))
    else:
        parser.print_help()
