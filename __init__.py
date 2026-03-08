"""
OpenClaw Message Formatter Skill
通用消息格式化 Skill - 支持 6 平台 4 格式

作者：小屁孩（御姐模式）
版本：1.0.0
"""

import os
import sys

# 支持直接运行和包导入两种模式
try:
    # 作为包导入（OpenClaw 使用）
    from .skill import MessageFormatterSkill
except ImportError:
    # 直接运行（测试使用）
    from skill import MessageFormatterSkill

__version__ = "1.0.0"
__author__ = "小屁孩（御姐模式）"


def register(openclaw):
    """
    注册 Skill 到 OpenClaw
    
    Args:
        openclaw: OpenClaw 实例
    
    Returns:
        MessageFormatterSkill: 注册的 Skill 实例
    """
    skill = MessageFormatterSkill()
    
    # 注册 Skill
    openclaw.skills.register('message-formatter', skill)
    
    # 注册命令
    openclaw.commands.register('format-message', skill.format_message_command)
    openclaw.commands.register('list-templates', skill.list_templates_command)
    openclaw.commands.register('preview-template', skill.preview_template_command)
    
    return skill


def unregister(openclaw):
    """
    从 OpenClaw 卸载 Skill
    
    Args:
        openclaw: OpenClaw 实例
    """
    # 卸载命令
    openclaw.commands.unregister('format-message')
    openclaw.commands.unregister('list-templates')
    openclaw.commands.unregister('preview-template')
    
    # 卸载 Skill
    openclaw.skills.unregister('message-formatter')
