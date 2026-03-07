"""
API 平台适配器
- JSON 格式
- 标准化响应
- 错误处理
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
import json


class APIAdapter:
    """API 平台适配器"""
    
    SUPPORTS_JSON = True
    DEFAULT_VERSION = 'v1'
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.version = self.config.get('version', self.DEFAULT_VERSION)
        self.include_metadata = self.config.get('include_metadata', True)
        self.indent = self.config.get('indent', 2)
    
    def adapt(self, content: str) -> Dict[str, Any]:
        """
        适配内容到 API
        
        Args:
            content: 原始内容
            
        Returns:
            Dict: API 响应
        """
        response = {
            'success': True,
            'data': {
                'content': content,
                'format': 'text'
            },
            'meta': self._create_metadata()
        }
        
        return response
    
    def _create_metadata(self) -> Dict[str, Any]:
        """创建元数据"""
        meta = {
            'timestamp': datetime.now().isoformat(),
            'version': self.version,
            'platform': 'api'
        }
        
        if self.include_metadata:
            meta['adapter'] = {
                'name': 'APIAdapter',
                'version': '1.0.0'
            }
        
        return meta
    
    def create_response(self, data: Any, success: bool = True,
                       message: str = None, errors: List[str] = None) -> Dict[str, Any]:
        """
        创建标准化 API 响应
        
        Args:
            data: 响应数据
            success: 是否成功
            message: 消息
            errors: 错误列表
            
        Returns:
            Dict: 标准化响应
        """
        response = {
            'success': success,
            'data': data,
            'meta': self._create_metadata()
        }
        
        if message:
            response['message'] = message
        
        if errors:
            response['errors'] = errors
        
        return response
    
    def create_error_response(self, error: str, code: str = None,
                             details: Dict = None) -> Dict[str, Any]:
        """
        创建错误响应
        
        Args:
            error: 错误消息
            code: 错误代码
            details: 详细信息
            
        Returns:
            Dict: 错误响应
        """
        response = {
            'success': False,
            'error': {
                'message': error,
                'code': code or 'UNKNOWN_ERROR',
                'timestamp': datetime.now().isoformat()
            },
            'meta': self._create_metadata()
        }
        
        if details:
            response['error']['details'] = details
        
        return response
    
    def create_paginated_response(self, data: List, total: int,
                                  page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        """
        创建分页响应
        
        Args:
            data: 数据列表
            total: 总数
            page: 当前页
            page_size: 每页大小
            
        Returns:
            Dict: 分页响应
        """
        total_pages = (total + page_size - 1) // page_size
        
        return self.create_response({
            'items': data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        })
    
    def format_message(self, content: str, metadata: Dict = None) -> Dict[str, Any]:
        """
        格式化消息为 API 格式
        
        Args:
            content: 消息内容
            metadata: 元数据
            
        Returns:
            Dict: 格式化的消息
        """
        message = {
            'id': self._generate_id(),
            'content': content,
            'created_at': datetime.now().isoformat(),
            'platform': 'api'
        }
        
        if metadata:
            message['metadata'] = metadata
        
        return message
    
    def _generate_id(self) -> str:
        """生成 ID"""
        import uuid
        return str(uuid.uuid4())
    
    def to_json(self, data: Any, pretty: bool = True) -> str:
        """
        转换为 JSON 字符串
        
        Args:
            data: 数据
            pretty: 是否格式化
            
        Returns:
            str: JSON 字符串
        """
        indent = self.indent if pretty else None
        return json.dumps(data, ensure_ascii=False, indent=indent)
    
    def from_json(self, json_str: str) -> Any:
        """
        从 JSON 字符串解析
        
        Args:
            json_str: JSON 字符串
            
        Returns:
            Any: 解析的数据
        """
        return json.loads(json_str)
    
    def validate_request(self, data: Dict, required_fields: List[str]) -> tuple:
        """
        验证请求
        
        Args:
            data: 请求数据
            required_fields: 必需字段
            
        Returns:
            tuple: (is_valid, errors)
        """
        errors = []
        
        for field in required_fields:
            if field not in data:
                errors.append(f'Missing required field: {field}')
            elif data[field] is None:
                errors.append(f'Field cannot be null: {field}')
        
        return len(errors) == 0, errors
    
    def get_platform_info(self) -> Dict[str, Any]:
        """获取平台信息"""
        return {
            'platform': 'api',
            'version': self.version,
            'supports_json': self.SUPPORTS_JSON,
            'include_metadata': self.include_metadata,
            'default_format': 'json'
        }
