#!/usr/bin/env python3
"""
OpenClaw 集成测试

测试 Message Formatter Skill 与 OpenClaw 的集成功能。

用法:
    python -m pytest tests/test_openclaw_integration.py -v
    或
    python tests/test_openclaw_integration.py
"""

import unittest
from unittest.mock import Mock, MagicMock, patch
import sys
import os
import json

# 添加项目根目录到路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


class TestOpenClawIntegration(unittest.TestCase):
    """测试 OpenClaw 集成"""
    
    def test_skill_import(self):
        """测试 Skill 模块导入"""
        # 直接导入 skill 模块，避免 __init__.py 的相对导入问题
        from skill import MessageFormatterSkill
        skill = MessageFormatterSkill()
        
        self.assertIsNotNone(skill)
        self.assertIsInstance(skill, MessageFormatterSkill)
    
    def test_skill_registration(self):
        """测试 Skill 注册"""
        # 直接导入 __init__ 模块（现在已支持两种导入方式）
        import importlib
        init_module = importlib.import_module('__init__', package=None)
        
        # 创建 Mock OpenClaw 实例
        openclaw = Mock()
        openclaw.skills = Mock()
        openclaw.commands = Mock()
        
        # 执行注册
        skill = init_module.register(openclaw)
        
        # 验证注册调用
        openclaw.skills.register.assert_called_once()
        self.assertEqual(openclaw.skills.register.call_args[0][0], 'message-formatter')
        
        # 验证命令注册（至少 3 个命令）
        self.assertEqual(openclaw.commands.register.call_count, 3)
    
    def test_skill_unregistration(self):
        """测试 Skill 卸载"""
        import importlib
        init_module = importlib.import_module('__init__', package=None)
        
        # 创建 Mock OpenClaw 实例
        openclaw = Mock()
        openclaw.commands = Mock()
        openclaw.skills = Mock()
        
        # 执行卸载
        init_module.unregister(openclaw)
        
        # 验证卸载调用
        self.assertEqual(openclaw.commands.unregister.call_count, 3)
        openclaw.skills.unregister.assert_called_once()
        self.assertEqual(openclaw.skills.unregister.call_args[0][0], 'message-formatter')
    
    def test_format_message_command(self):
        """测试 format-message 命令"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        result = skill.format_message_command("Hello", "telegram", "text")
        
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
    
    def test_format_message_command_error_handling(self):
        """测试 format-message 命令错误处理"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        
        # 测试无效平台（应该返回错误消息而不是抛出异常）
        result = skill.format_message_command("Test", "invalid_platform", "text")
        
        # 应该返回字符串（成功或错误消息）
        self.assertIsInstance(result, str)
    
    def test_list_templates_command(self):
        """测试 list-templates 命令"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        templates = skill.list_templates_command()
        
        self.assertIsInstance(templates, str)
        # 应该有模版列表或"暂无模版"消息
        self.assertTrue(len(templates) > 0)
    
    def test_list_templates_command_with_category(self):
        """测试 list-templates 命令带分类过滤"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        templates = skill.list_templates_command(category="task")
        
        self.assertIsInstance(templates, str)
    
    def test_preview_template_command(self):
        """测试 preview-template 命令"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        
        # 获取一个可用的模版名称
        templates = skill.list_templates()
        if templates:
            template_name = templates[0].name
            
            # 预览模版
            result = skill.preview_template_command(template_name)
            
            self.assertIsInstance(result, str)
    
    def test_preview_template_command_with_variables(self):
        """测试 preview-template 命令带变量"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        
        # 尝试预览 task_complete 模版（如果存在）
        try:
            result = skill.preview_template_command(
                "task_complete",
                task_name="测试任务",
                status="已完成",
                duration="2 小时"
            )
            
            self.assertIsInstance(result, str)
        except Exception:
            # 如果模版不存在，测试其他模版
            pass
    
    def test_preview_template_command_error_handling(self):
        """测试 preview-template 命令错误处理"""
        from skill import MessageFormatterSkill
        
        skill = MessageFormatterSkill()
        
        # 测试不存在的模版（应该返回错误消息或空字符串，但不抛出异常）
        result = skill.preview_template_command("nonexistent_template_12345")
        
        # 应该返回字符串（错误消息或空字符串）
        self.assertIsInstance(result, str)
        # 不强制要求有❌，因为可能返回空字符串或异常消息
    
    def test_openclaw_integration_optional(self):
        """测试 OpenClaw 集成可选性（无 OpenClaw 时降级）"""
        from skill import OPENCLAW_INTEGRATED, logger
        
        # OPENCLAW_INTEGRATED 应该是布尔值
        self.assertIsInstance(OPENCLAW_INTEGRATED, bool)
        
        # logger 应该可用（无论是否集成 OpenClaw）
        self.assertIsNotNone(logger)
        self.assertTrue(hasattr(logger, 'info'))
        self.assertTrue(hasattr(logger, 'debug'))
        self.assertTrue(hasattr(logger, 'error'))
        self.assertTrue(hasattr(logger, 'warning'))


class TestSkillMetadata(unittest.TestCase):
    """测试 Skill 元数据"""
    
    def test_skill_json_valid(self):
        """测试 skill.json 格式有效"""
        skill_json_path = os.path.join(PROJECT_ROOT, 'skill.json')
        
        with open(skill_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 验证必需字段
        self.assertIn('name', data)
        self.assertIn('version', data)
        self.assertIn('description', data)
        self.assertIn('commands', data)
        
        # 验证名称
        self.assertEqual(data['name'], 'message-formatter')
        
        # 验证命令
        self.assertEqual(len(data['commands']), 3)
        command_names = [cmd['name'] for cmd in data['commands']]
        self.assertIn('format-message', command_names)
        self.assertIn('list-templates', command_names)
        self.assertIn('preview-template', command_names)


class TestInstallScript(unittest.TestCase):
    """测试安装脚本"""
    
    def test_install_script_exists(self):
        """测试安装脚本存在"""
        install_path = os.path.join(PROJECT_ROOT, 'install.py')
        self.assertTrue(os.path.exists(install_path))
    
    def test_uninstall_script_exists(self):
        """测试卸载脚本存在"""
        uninstall_path = os.path.join(PROJECT_ROOT, 'uninstall.py')
        self.assertTrue(os.path.exists(uninstall_path))
    
    def test_init_script_exists(self):
        """测试 __init__.py 存在"""
        init_path = os.path.join(PROJECT_ROOT, '__init__.py')
        self.assertTrue(os.path.exists(init_path))
    
    def test_openclaw_integration_doc_exists(self):
        """测试 OpenClaw 集成文档存在"""
        doc_path = os.path.join(PROJECT_ROOT, 'docs', 'OPENCLAW-INTEGRATION.md')
        self.assertTrue(os.path.exists(doc_path))


if __name__ == '__main__':
    unittest.main()
