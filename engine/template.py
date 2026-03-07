"""
模版管理 - 加载模版、渲染内容、热重载
"""

import os
import json
from typing import Dict, Any, Optional, List
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

from jinja2 import Environment, FileSystemLoader, BaseLoader, Template


@dataclass
class TemplateInfo:
    """模版信息"""
    name: str
    path: str
    format: str
    category: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    variables: List[str] = None


class TemplateManager:
    """模版管理器"""
    
    def __init__(self, template_dir: Optional[str] = None):
        """
        初始化模版管理器
        
        Args:
            template_dir: 模版目录路径
        """
        self.template_dir = template_dir or self._get_default_template_dir()
        self.templates: Dict[str, Template] = {}
        self.template_info: Dict[str, TemplateInfo] = {}
        self.jinja_env = None
        
        self._init_jinja()
        self._load_templates()
    
    def _get_default_template_dir(self) -> str:
        """获取默认模版目录"""
        # 相对于当前文件的位置
        base_dir = Path(__file__).parent.parent
        return str(base_dir / 'templates')
    
    def _init_jinja(self):
        """初始化 Jinja 环境"""
        if os.path.exists(self.template_dir):
            self.jinja_env = Environment(
                loader=FileSystemLoader(self.template_dir),
                auto_reload=True,
                cache_size=100,
                trim_blocks=True,
                lstrip_blocks=True
            )
        else:
            # 使用内存加载器
            self.jinja_env = Environment(loader=BaseLoader())
    
    def _load_templates(self):
        """加载所有模版"""
        if not os.path.exists(self.template_dir):
            return
        
        for format_dir in os.listdir(self.template_dir):
            format_path = os.path.join(self.template_dir, format_dir)
            if not os.path.isdir(format_path):
                continue
            
            for template_file in os.listdir(format_path):
                if not template_file.endswith(('.txt', '.md', '.html', '.json')):
                    continue
                
                template_name = os.path.splitext(template_file)[0]
                template_path = os.path.join(format_dir, template_file)
                
                try:
                    template = self.jinja_env.get_template(template_path)
                    key = f"{format_dir}/{template_name}"
                    self.templates[key] = template
                    
                    # 提取变量
                    variables = self._extract_variables(template)
                    
                    self.template_info[key] = TemplateInfo(
                        name=template_name,
                        path=template_path,
                        format=format_dir,
                        category=template_name.split('_')[0] if '_' in template_name else 'custom',
                        variables=variables
                    )
                except Exception as e:
                    print(f"Failed to load template {template_path}: {e}")
    
    def _extract_variables(self, template: Template) -> List[str]:
        """提取模版变量"""
        variables = []
        try:
            # 尝试从模板源解析
            source = template.source if hasattr(template, 'source') else template.render.__self__.environment.get_loader().get_source(template.environment, template.name)[0]
            ast = template.environment.parse(source)
            
            for node in ast.find_all(jinja2.nodes.Name):
                if isinstance(node.ctx, jinja2.nodes.Load):
                    variables.append(node.name)
        except:
            pass  # 无法提取变量时使用空列表
        
        return list(set(variables))
    
    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        """
        渲染模版
        
        Args:
            template_name: 模版名称 (格式/名称，如：markdown/task_complete)
            context: 渲染上下文
            
        Returns:
            str: 渲染结果
        """
        # 尝试直接查找
        if template_name in self.templates:
            template = self.templates[template_name]
        else:
            # 尝试自动补全格式
            for fmt in ['text', 'markdown', 'html', 'json']:
                key = f"{fmt}/{template_name}"
                if key in self.templates:
                    template = self.templates[key]
                    break
            else:
                # 使用内置默认模版
                return self._render_default(template_name, context)
        
        try:
            return template.render(**context)
        except Exception as e:
            raise TemplateRenderError(f"Failed to render template {template_name}: {e}")
    
    def _render_default(self, template_name: str, context: Dict[str, Any]) -> str:
        """渲染默认模版"""
        content = context.get('content', '')
        title = context.get('title', '')
        
        if title:
            return f"{title}\n\n{content}"
        return content
    
    def get_template(self, template_name: str) -> Optional[Template]:
        """获取模版对象"""
        return self.templates.get(template_name)
    
    def get_template_info(self, template_name: str) -> Optional[TemplateInfo]:
        """获取模版信息"""
        return self.template_info.get(template_name)
    
    def list_templates(self, category: Optional[str] = None,
                      format: Optional[str] = None) -> List[TemplateInfo]:
        """
        列出模版
        
        Args:
            category: 分类过滤
            format: 格式过滤
            
        Returns:
            List[TemplateInfo]: 模版信息列表
        """
        results = []
        
        for info in self.template_info.values():
            if category and info.category != category:
                continue
            if format and info.format != format:
                continue
            results.append(info)
        
        return results
    
    def get_categories(self) -> List[str]:
        """获取所有分类"""
        categories = set()
        for info in self.template_info.values():
            categories.add(info.category)
        return list(categories)
    
    def get_formats(self) -> List[str]:
        """获取所有格式"""
        formats = set()
        for info in self.template_info.values():
            formats.add(info.format)
        return list(formats)
    
    def reload(self):
        """重新加载模版（热重载）"""
        self.templates.clear()
        self.template_info.clear()
        self._load_templates()
    
    def add_template(self, name: str, content: str, format: str = 'text'):
        """
        添加模版
        
        Args:
            name: 模版名称
            content: 模版内容
            format: 格式类型
        """
        template = self.jinja_env.from_string(content)
        key = f"{format}/{name}"
        self.templates[key] = template
        
        self.template_info[key] = TemplateInfo(
            name=name,
            path=f"memory://{format}/{name}",
            format=format,
            category=name.split('_')[0] if '_' in name else 'custom',
            variables=self._extract_variables(template)
        )
    
    def remove_template(self, name: str, format: str = 'text'):
        """移除模版"""
        key = f"{format}/{name}"
        if key in self.templates:
            del self.templates[key]
        if key in self.template_info:
            del self.template_info[key]


class TemplateRenderError(Exception):
    """模版渲染错误"""
    pass


# 导入 jinja2.nodes 用于变量提取
import jinja2.nodes
