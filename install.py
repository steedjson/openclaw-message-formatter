#!/usr/bin/env python3
"""
Message Formatter Skill 安装脚本

用法:
    python install.py

功能:
    - 检查 Python 版本
    - 安装依赖
    - 验证安装
"""

import sys
import subprocess
from pathlib import Path


def check_python_version():
    """检查 Python 版本"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")


def check_openclaw():
    """检查 OpenClaw 是否安装"""
    try:
        import openclaw
        print(f"✅ OpenClaw installed: {openclaw.__version__ if hasattr(openclaw, '__version__') else 'unknown'}")
        return True
    except ImportError:
        print("⚠️  OpenClaw not found (optional for manual installation)")
        return False


def install_dependencies():
    """安装依赖"""
    requirements = Path(__file__).parent / 'requirements.txt'
    if requirements.exists():
        print("📦 Installing dependencies...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', str(requirements)])
        print("✅ Dependencies installed")
    else:
        print("⚠️  requirements.txt not found, skipping dependencies")


def verify_installation():
    """验证安装"""
    print("\n🔍 Verifying installation...")
    
    try:
        from skill import MessageFormatterSkill
        skill = MessageFormatterSkill()
        print("✅ Skill module loaded")
        
        # 测试基本功能
        platforms = skill.get_supported_platforms()
        print(f"✅ Supported platforms: {len(platforms)}")
        
        formats = skill.get_supported_formats()
        print(f"✅ Supported formats: {len(formats)}")
        
        templates = skill.list_templates()
        print(f"✅ Templates available: {len(templates)}")
        
        print("\n✅ Installation verified successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Verification failed: {e}")
        return False


def main():
    print("🚀 Installing Message Formatter Skill...")
    print("=" * 50)
    
    check_python_version()
    check_openclaw()
    install_dependencies()
    
    if verify_installation():
        print("\n" + "=" * 50)
        print("✅ Installation complete!")
        print("\n💡 Usage:")
        print("  # OpenClaw 命令方式")
        print("  openclaw message-formatter format-message 'Hello' --platform telegram")
        print("  openclaw message-formatter list-templates")
        print("  openclaw message-formatter preview-template task_complete task_name='测试'")
        print("\n  # Python 直接调用")
        print("  python skill.py format-message 'Hello' --platform telegram")
        print("\n📚 Documentation: docs/")
    else:
        print("\n❌ Installation failed. Please check the errors above.")
        sys.exit(1)


if __name__ == '__main__':
    main()
