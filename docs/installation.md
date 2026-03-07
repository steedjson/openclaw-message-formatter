# 安装指南

## 系统要求

- Python 3.8+
- pip 20.0+
- 内存：至少 50MB 可用空间
- 存储：至少 100MB 可用空间

## 快速安装

### 1. 克隆项目

```bash
git clone https://github.com/steedjson/openclaw-message-formatter.git
cd openclaw-message-formatter
```

### 2. 创建虚拟环境（推荐）

```bash
# macOS/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 验证安装

```bash
# 运行测试
python -m pytest tests/ -v

# 或简单测试
python skill.py format-message "Hello, World!"
```

## 配置说明

### 默认配置

配置文件位于 `config/default-config.json`

```json
{
  "format": {
    "defaultOutputFormat": "auto",
    "autoDetectPlatform": true
  },
  "cache": {
    "enabled": true,
    "ttl": 60,
    "maxSize": 1000
  },
  "plugins": {
    "emoji": {"enabled": true},
    "progress": {"enabled": true},
    "table": {"enabled": true},
    "code": {"enabled": true}
  }
}
```

### 自定义配置

创建 `config/custom-config.json`：

```json
{
  "cache": {
    "enabled": true,
    "ttl": 120,
    "maxSize": 2000
  },
  "platforms": {
    "telegram": {
      "parseMode": "html"
    }
  }
}
```

## OpenClaw 集成

### 1. 复制 Skill

```bash
cp -r openclaw-message-formatter ~/.openclaw/skills/
```

### 2. 注册 Skill

在 OpenClaw 配置中添加：

```json
{
  "skills": [
    {
      "name": "message-formatter",
      "path": "~/.openclaw/skills/openclaw-message-formatter"
    }
  ]
}
```

### 3. 重启 OpenClaw

```bash
openclaw restart
```

## 验证安装

### 方法 1：命令行测试

```bash
python skill.py format-message "测试消息" --platform telegram
```

### 方法 2：Python 测试

```python
from skill import MessageFormatterSkill

skill = MessageFormatterSkill()
result = skill.format_message("Hello!", platform="telegram")
print(result)
```

### 方法 3：运行完整测试

```bash
pytest tests/ -v --cov=core --cov=engine --cov=plugins
```

## 故障排除

### 问题 1：依赖安装失败

```bash
# 升级 pip
pip install --upgrade pip

# 清除缓存重试
pip cache purge
pip install -r requirements.txt
```

### 问题 2：导入错误

确保在正确的目录：

```bash
cd openclaw-message-formatter
python skill.py --help
```

### 问题 3：权限问题

```bash
# 设置正确的权限
chmod +x skill.py
chmod -R 755 config/ templates/
```

## 卸载

```bash
# 删除项目目录
rm -rf openclaw-message-formatter

# 或从 OpenClaw 移除
rm -rf ~/.openclaw/skills/openclaw-message-formatter
```

## 更新

```bash
cd openclaw-message-formatter
git pull origin main
pip install -r requirements.txt --upgrade
```

---

安装完成后，请阅读 [使用指南](usage-guide.md) 开始使用！
