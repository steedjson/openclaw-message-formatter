"""
测试缓存管理器
"""

import pytest
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.cache import CacheManager


class TestCacheManager:
    """测试缓存管理器"""
    
    def setup_method(self):
        """设置测试环境"""
        self.cache = CacheManager(max_size=100, default_ttl=60)
    
    def test_set_and_get(self):
        """测试设置和获取"""
        self.cache.set("key1", "value1")
        result = self.cache.get("key1")
        
        assert result == "value1"
    
    def test_get_nonexistent(self):
        """测试获取不存在的键"""
        result = self.cache.get("nonexistent")
        
        assert result is None
    
    def test_ttl_expiration(self):
        """测试 TTL 过期"""
        # 设置一个立即过期的缓存
        self.cache.set("expire_key", "value", ttl=0)
        time.sleep(0.1)  # 等待过期
        
        result = self.cache.get("expire_key")
        assert result is None
    
    def test_lru_eviction(self):
        """测试 LRU 淘汰"""
        small_cache = CacheManager(max_size=3, default_ttl=60)
        
        small_cache.set("key1", "value1")
        small_cache.set("key2", "value2")
        small_cache.set("key3", "value3")
        
        # 访问 key1，使其成为最近使用的
        small_cache.get("key1")
        
        # 添加新键，应该淘汰 key2（最久未使用）
        small_cache.set("key4", "value4")
        
        assert small_cache.get("key1") == "value1"
        assert small_cache.get("key2") is None  # 被淘汰
        assert small_cache.get("key3") == "value3"
        assert small_cache.get("key4") == "value4"
    
    def test_delete(self):
        """测试删除"""
        self.cache.set("to_delete", "value")
        result = self.cache.delete("to_delete")
        
        assert result is True
        assert self.cache.get("to_delete") is None
    
    def test_delete_nonexistent(self):
        """测试删除不存在的键"""
        result = self.cache.delete("nonexistent")
        
        assert result is False
    
    def test_clear(self):
        """测试清空"""
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        
        self.cache.clear()
        
        assert len(self.cache) == 0
        assert self.cache.get("key1") is None
    
    def test_stats(self):
        """测试统计"""
        self.cache.set("key1", "value1")
        self.cache.get("key1")  # hit
        self.cache.get("nonexistent")  # miss
        
        stats = self.cache.get_stats()
        
        assert stats["total_entries"] == 1
        assert stats["total_hits"] == 1
        assert stats["total_misses"] >= 1  # 至少 1 次 miss
        # 命中率应该是 100% (1 hit / 1 total = 100%)
        assert stats["hit_rate"] >= 50.0
    
    def test_cleanup(self):
        """测试清理过期条目"""
        # 设置一些立即过期的缓存
        self.cache.set("expire1", "value1", ttl=0)
        self.cache.set("expire2", "value2", ttl=0)
        self.cache.set("valid", "value3", ttl=60)
        
        time.sleep(0.1)
        
        cleaned = self.cache.cleanup()
        
        assert cleaned == 2
        assert len(self.cache) == 1
    
    def test_contains(self):
        """测试包含检查"""
        self.cache.set("key1", "value1")
        
        assert "key1" in self.cache
        assert "nonexistent" not in self.cache
    
    def test_keys_values_items(self):
        """测试键、值、项"""
        self.cache.set("key1", "value1")
        self.cache.set("key2", "value2")
        
        assert "key1" in self.cache.keys()
        assert "value1" in self.cache.values()
        assert ("key1", "value1") in self.cache.items()
    
    def test_update_existing_key(self):
        """测试更新已存在的键"""
        self.cache.set("key1", "value1")
        self.cache.set("key1", "value2")
        
        assert self.cache.get("key1") == "value2"
    
    def test_custom_ttl(self):
        """测试自定义 TTL"""
        self.cache.set("key1", "value1", ttl=1)
        
        assert self.cache.get("key1") == "value1"
        time.sleep(1.1)
        assert self.cache.get("key1") is None
    
    def test_memory_estimation(self):
        """测试内存估算"""
        self.cache.set("key1", "value1" * 100)
        
        stats = self.cache.get_stats()
        assert stats["memory_size_bytes"] > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
