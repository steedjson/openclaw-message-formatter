"""
缓存管理 - LRU 内存缓存、TTL 控制、缓存统计
"""

import time
from typing import Dict, Any, Optional, Tuple, List
from dataclasses import dataclass, field
from collections import OrderedDict
from datetime import datetime


@dataclass
class CacheEntry:
    """缓存条目"""
    key: str
    value: Any
    created_at: float
    expires_at: float
    access_count: int = 0
    last_accessed: float = field(default_factory=time.time)


@dataclass
class CacheStats:
    """缓存统计"""
    total_entries: int = 0
    total_hits: int = 0
    total_misses: int = 0
    hit_rate: float = 0.0
    evictions: int = 0
    expirations: int = 0
    memory_size_bytes: int = 0
    last_cleanup: Optional[datetime] = None


class CacheManager:
    """缓存管理器 - LRU + TTL"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 60):
        """
        初始化缓存管理器
        
        Args:
            max_size: 最大缓存条目数
            default_ttl: 默认 TTL（秒）
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._stats = CacheStats()
        self._lock = False  # 简单锁标记
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存
        
        Args:
            key: 缓存键
            
        Returns:
            Optional[Any]: 缓存值，不存在或过期返回 None
        """
        if key not in self._cache:
            self._stats.total_misses += 1
            return None
        
        entry = self._cache[key]
        
        # 检查是否过期
        if time.time() > entry.expires_at:
            self._remove(key)
            self._stats.expirations += 1
            self._stats.total_misses += 1
            return None
        
        # 更新访问信息
        entry.access_count += 1
        entry.last_accessed = time.time()
        
        # LRU: 移到末尾
        self._cache.move_to_end(key)
        
        self._stats.total_hits += 1
        self._update_hit_rate()
        
        return entry.value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒），None 使用默认值
        """
        now = time.time()
        ttl = ttl if ttl is not None else self.default_ttl
        
        # 如果已存在，先移除
        if key in self._cache:
            self._remove(key)
        
        # 检查是否需要清理
        if len(self._cache) >= self.max_size:
            self._evict_lru()
        
        # 创建新条目
        entry = CacheEntry(
            key=key,
            value=value,
            created_at=now,
            expires_at=now + ttl,
            access_count=0,
            last_accessed=now
        )
        
        self._cache[key] = entry
        self._stats.total_entries = len(self._cache)
    
    def delete(self, key: str) -> bool:
        """
        删除缓存
        
        Args:
            key: 缓存键
            
        Returns:
            bool: 是否成功删除
        """
        if key in self._cache:
            self._remove(key)
            return True
        return False
    
    def clear(self):
        """清空缓存"""
        self._cache.clear()
        self._stats.total_entries = 0
        self._stats.total_hits = 0
        self._stats.total_misses = 0
        self._stats.hit_rate = 0.0
        self._stats.evictions = 0
        self._stats.expirations = 0
    
    def _remove(self, key: str):
        """移除缓存条目"""
        if key in self._cache:
            del self._cache[key]
            self._stats.total_entries = len(self._cache)
    
    def _evict_lru(self):
        """淘汰最近最少使用的条目"""
        if self._cache:
            # 第一个是最少使用的
            oldest_key = next(iter(self._cache))
            self._remove(oldest_key)
            self._stats.evictions += 1
    
    def _update_hit_rate(self):
        """更新命中率"""
        total = self._stats.total_hits + self._stats.total_misses
        if total > 0:
            self._stats.hit_rate = self._stats.total_hits / total * 100
    
    def cleanup(self) -> int:
        """
        清理过期条目
        
        Returns:
            int: 清理的条目数
        """
        now = time.time()
        expired_keys = []
        
        for key, entry in self._cache.items():
            if now > entry.expires_at:
                expired_keys.append(key)
        
        for key in expired_keys:
            self._remove(key)
            self._stats.expirations += 1
        
        self._stats.last_cleanup = datetime.now()
        
        return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return {
            'total_entries': self._stats.total_entries,
            'max_size': self.max_size,
            'usage_percent': round(self._stats.total_entries / self.max_size * 100, 2) if self.max_size > 0 else 0,
            'total_hits': self._stats.total_hits,
            'total_misses': self._stats.total_misses,
            'hit_rate': round(self._stats.hit_rate, 2),
            'evictions': self._stats.evictions,
            'expirations': self._stats.expirations,
            'last_cleanup': self._stats.last_cleanup.isoformat() if self._stats.last_cleanup else None,
            'memory_size_bytes': self._estimate_memory_size()
        }
    
    def _estimate_memory_size(self) -> int:
        """估算内存使用"""
        # 简单估算
        total_size = 0
        for entry in self._cache.values():
            # 键大小 + 值大小（粗略估算）
            total_size += len(entry.key) + len(str(entry.value)) + 100  # 额外开销
        return total_size
    
    def keys(self) -> List[str]:
        """获取所有缓存键"""
        return list(self._cache.keys())
    
    def values(self) -> List[Any]:
        """获取所有缓存值"""
        return [entry.value for entry in self._cache.values()]
    
    def items(self) -> List[Tuple[str, Any]]:
        """获取所有缓存项"""
        return [(key, entry.value) for key, entry in self._cache.items()]
    
    def __len__(self) -> int:
        """获取缓存大小"""
        return len(self._cache)
    
    def __contains__(self, key: str) -> bool:
        """检查键是否存在"""
        return key in self._cache and time.time() <= self._cache[key].expires_at
