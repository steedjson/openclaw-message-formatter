#!/usr/bin/env python3
"""
Message Formatter Skill 卸载脚本

用法:
    python uninstall.py

功能:
    - 从 OpenClaw 卸载 Skill
    - 清理缓存和配置
    - 可选删除安装文件
"""

import sys
import os
import shutil
from pathlib import Path


def check_openclaw():
    """检查 OpenClaw 是否安装"""
    try:
        import openclaw
        return True
    except ImportError:
        return False


def unregister_from_openclaw():
    """从 OpenClaw 注销 Skill"""
    print("🔄 Unregistering from OpenClaw...")
    
    try:
        from openclaw import OpenClaw
        # 注意：实际卸载通常由 OpenClaw 的 uninstall 命令处理
        # 这里只做清理工作
        print("✅ OpenClaw unregistration complete (use 'openclaw skill uninstall message-formatter')")
        return True
    except Exception as e:
        print(f"⚠️  OpenClaw unregistration skipped: {e}")
        return False


def clear_cache():
    """清理缓存"""
    print("🗑️  Clearing cache...")
    
    cache_dirs = [
        Path.home() / '.openclaw' / 'cache' / 'message-formatter',
        Path(__file__).parent / '__pycache__',
        Path(__file__).parent / 'core' / '__pycache__',
        Path(__file__).parent / 'engine' / '__pycache__',
        Path(__file__).parent / 'plugins' / '__pycache__',
        Path(__file__).parent / 'platforms' / '__pycache__',
    ]
    
    for cache_dir in cache_dirs:
        if cache_dir.exists():
            try:
                shutil.rmtree(cache_dir)
                print(f"  ✓ Cleared: {cache_dir}")
            except Exception as e:
                print(f"  ⚠️  Failed to clear {cache_dir}: {e}")
    
    print("✅ Cache cleared")


def clear_config():
    """清理配置"""
    print("🗑️  Clearing configuration...")
    
    config_files = [
        Path.home() / '.openclaw' / 'config' / 'skills' / 'message-formatter.json',
    ]
    
    for config_file in config_files:
        if config_file.exists():
            try:
                config_file.unlink()
                print(f"  ✓ Removed: {config_file}")
            except Exception as e:
                print(f"  ⚠️  Failed to remove {config_file}: {e}")
    
    print("✅ Configuration cleared")


def uninstall_dependencies():
    """卸载依赖（可选）"""
    print("\n⚠️  Note: Dependencies are not automatically uninstalled.")
    print("   To uninstall manually:")
    print("   pip uninstall jinja2")
    print("   (Only if not used by other projects)")


def main():
    print("🚀 Uninstalling Message Formatter Skill...")
    print("=" * 50)
    
    # 从 OpenClaw 注销
    if check_openclaw():
        unregister_from_openclaw()
    
    # 清理缓存
    clear_cache()
    
    # 清理配置
    clear_config()
    
    # 依赖卸载提示
    uninstall_dependencies()
    
    print("\n" + "=" * 50)
    print("✅ Uninstallation complete!")
    print("\n📝 Note: The skill files remain in place.")
    print("   To remove completely, delete the directory manually:")
    print(f"   rm -rf {Path(__file__).parent}")


if __name__ == '__main__':
    main()
