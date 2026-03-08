# OpenClaw 集成文档

本文档介绍如何将 Message Formatter Skill 集成到 OpenClaw 平台。

---

## 📋 目录

- [快速开始](#快速开始)
- [Skill 注册机制](#skill-注册机制)
- [命令接口](#命令接口)
- [配置集成](#配置集成)
- [日志系统](#日志系统)
- [故障排查](#故障排查)

---

## 🚀 快速开始

### 方式 1: OpenClaw 直接安装（推荐）

```bash
openclaw skill install github:steedjson/openclaw-message-formatter
```

### 方式 2: 手动安装

```bash
# 克隆项目
git clone https://github.com/steedjson/openclaw-message-formatter.git
cd openclaw-message-formatter

# 运行安装脚本
python install.py

# 验证安装
python skill.py list-templates
```

---

## 🏗️ Skill 注册机制

### 注册流程

Message Formatter Skill 通过 `__init__.py` 中的 `register()` 函数注册到 OpenClaw：

```python
# __init__.py
def register(openclaw):
    """注册 Skill 到 OpenClaw"""
    skill = MessageFormatterSkill()
    
    # 注册 Skill
    openclaw.skills.register('message-formatter', skill)
    
    # 注册命令
    openclaw.commands.register('format-message', skill.format_message_command)
    openclaw.commands.register('list-templates', skill.list_templates_command)
    openclaw.commands.register('preview-template', skill.preview_template_command)
    
    return skill
```

### 卸载流程

```python
def unregister(openclaw):
    """从 OpenClaw 卸载 Skill"""
    # 卸载命令
    openclaw.commands.unregister('format-message')
    openclaw.commands.unregister('list-templates')
    openclaw.commands.unregister('preview-template')
    
    # 卸载 Skill
    openclaw.skills.unregister('message-formatter')
```

---

## 💡 命令接口

### format-message

格式化消息内容。

**用法**:
```bash
openclaw message-formatter format-message "Hello World" --platform telegram --format text
```

**参数**:
- `message`: 要格式化的消息（必需）
- `--platform`: 目标平台，可选值：telegram, wechat, discord, slack, web, api（默认：telegram）
- `--format`: 输出格式，可选值：text, markdown, html, json（默认：auto）

**示例**:
```bash
# 格式化为 Telegram 消息
openclaw message-formatter format-message "# 任务完成\n✅ 成功！" --platform telegram

# 格式化为 Discord Markdown
openclaw message-formatter format-message "**重要通知**" --platform discord --format markdown
```

### list-templates

列出所有可用模版。

**用法**:
```bash
openclaw message-formatter list-templates [--category <分类>]
```

**参数**:
- `--category`: 分类过滤（可选）

**示例**:
```bash
# 列出所有模版
openclaw message-formatter list-templates

# 只列出任务相关模版
openclaw message-formatter list-templates --category task
```

### preview-template

预览模版渲染效果。

**用法**:
```bash
openclaw message-formatter preview-template <模版名称> [变量=值 ...]
```

**参数**:
- `template_name`: 模版名称（必需）
- `变量=值`: 模版变量（可选，多个）

**示例**:
```bash
# 预览任务完成模版
openclaw message-formatter preview-template task_complete \
  task_name="测试任务" \
  status="已完成" \
  duration="2 小时"
```

---

## ⚙️ 配置集成

### 配置路径

Skill 支持 OpenClaw 标准配置路径：

```python
# 优先使用 OpenClaw 配置路径
try:
    from openclaw.config import get_skill_config_path
    config_path = get_skill_config_path('message-formatter', 'default-config.json')
except ImportError:
    # 回退到本地配置
    config_path = Path(__file__).parent / 'config' / 'default-config.json'
```

### 配置文件位置

- **OpenClaw 模式**: `~/.openclaw/config/skills/message-formatter/default-config.json`
- **独立模式**: `./config/default-config.json`

### 配置热更新

Skill 支持配置热更新，修改配置后无需重启：

```python
# 配置结构
{
  "formatter": {
    "defaultPlatform": "telegram",
    "defaultFormat": "auto"
  },
  "cache": {
    "enabled": true,
    "maxSize": 1000,
    "ttl": 60
  },
  "plugins": {
    "emoji": {"enabled": true},
    "progress": {"enabled": true},
    "table": {"enabled": true},
    "code": {"enabled": true}
  }
}
```

---

## 📝 日志系统

### 日志集成

Skill 集成 OpenClaw 日志系统：

```python
# 优先使用 OpenClaw 日志
try:
    from openclaw.logging import get_logger
    logger = get_logger('message-formatter')
except ImportError:
    # 回退到标准 logging
    import logging
    logger = logging.getLogger(__name__)
```

### 日志级别

- **INFO**: 命令执行、配置加载
- **DEBUG**: 详细处理过程
- **ERROR**: 错误信息
- **WARNING**: 警告信息

### 查看日志

```bash
# OpenClaw 日志查看
openclaw logs message-formatter

# 或直接查看日志文件
tail -f ~/.openclaw/logs/message-formatter.log
```

---

## 🔧 故障排查

### 问题 1: Skill 无法注册

**症状**: `openclaw skill install` 失败

**解决**:
```bash
# 检查 OpenClaw 版本
openclaw --version

# 检查 Skill 元数据
cat skill.json

# 手动测试注册
python -c "from skill import MessageFormatterSkill; print('OK')"
```

### 问题 2: 命令无法执行

**症状**: `openclaw message-formatter format-message` 无响应

**解决**:
```bash
# 检查命令注册
openclaw commands list | grep message

# 测试 Skill 实例
python skill.py format-message "test" --platform telegram

# 查看日志
openclaw logs message-formatter --tail 100
```

### 问题 3: 配置未加载

**症状**: 使用默认配置而非自定义配置

**解决**:
```bash
# 检查配置文件位置
ls -la ~/.openclaw/config/skills/message-formatter/

# 验证配置格式
python -m json.tool config/default-config.json

# 重启 OpenClaw
openclaw gateway restart
```

### 问题 4: 依赖缺失

**症状**: `ModuleNotFoundError: No module named 'jinja2'`

**解决**:
```bash
# 重新安装依赖
pip install -r requirements.txt

# 或单独安装
pip install jinja2
```

---

## 📚 相关文档

- [安装指南](installation.md) - 详细安装步骤
- [使用指南](usage-guide.md) - 基本使用和高级用法
- [API 参考](api-reference.md) - 完整 API 文档

---

## 🤝 支持

遇到问题？

1. 查看日志：`openclaw logs message-formatter`
2. 检查文档：`docs/`
3. 提交 Issue：https://github.com/steedjson/openclaw-message-formatter/issues

---

_Made with ❤️ by 小屁孩（御姐模式）_
