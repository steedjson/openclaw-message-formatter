# 使用指南

## 基本使用

### 1. 导入 Skill

```python
from skill import MessageFormatterSkill

skill = MessageFormatterSkill()
```

### 2. 格式化消息

```python
result = skill.format_message(
    message="# 任务完成\n\n项目已交付！",
    platform="discord",
    output_format="markdown"
)

print(result.content)
```

### 3. 检查结果

```python
if result.success:
    print(f"格式化成功：{result.content}")
    print(f"处理时间：{result.processing_time_ms}ms")
    print(f"消息分片：{len(result.parts)} 部分")
else:
    print(f"格式化失败：{result.error}")
```

## 平台支持

### Telegram

```python
result = skill.format_message(
    message="**重要通知**\n\n会议时间变更",
    platform="telegram",
    output_format="text"
)
```

特点：
- 最大 4096 字符
- 支持 Markdown
- 自动转义特殊字符

### WeChat

```python
result = skill.format_message(
    message="温馨提示：明天有雨，记得带伞",
    platform="wechat"
)
```

特点：
- 最大 2000 字符
- 纯文本格式
- 链接自动处理

### Discord

```python
result = skill.format_message(
    message="# 更新通知\n\n## 新功能\n- 功能 A\n- 功能 B",
    platform="discord",
    output_format="markdown"
)
```

特点：
- 支持 Markdown
- 支持 Embed
- 支持 Emoji

### Slack

```python
result = skill.format_message(
    message="*项目进度更新*\n\n完成度：80%",
    platform="slack"
)
```

特点：
- Blocks 格式
- 支持交互元素
- 支持附件

### Web

```python
result = skill.format_message(
    message="<h1>欢迎</h1><p>这是一条消息</p>",
    platform="web",
    output_format="html"
)
```

特点：
- HTML 格式
- 响应式设计
- 主题适配

### API

```python
result = skill.format_message(
    message="API 响应数据",
    platform="api",
    output_format="json"
)
```

特点：
- JSON 格式
- 标准化响应
- 包含元数据

## 高级用法

### 1. 使用模版

```python
# 渲染模版
content = skill.render_template("task_complete", {
    "task_name": "项目开发",
    "completion_time": "2026-03-08 14:00",
    "duration": "2 小时",
    "result": "成功"
})

# 或使用模版格式化
result = skill.format_with_template(
    template_name="task_progress",
    context={
        "task_name": "测试任务",
        "progress": 75,
        "current_step": 3,
        "total_steps": 4,
        "eta": "10 分钟"
    },
    platform="discord"
)
```

### 2. 列出模版

```python
templates = skill.list_templates()
for t in templates:
    print(f"{t.name} ({t.format})")

# 按分类过滤
task_templates = skill.list_templates(category="task")
```

### 3. 性能监控

```python
# 获取性能指标
metrics = skill.get_metrics()
print(f"总请求：{metrics['total_requests']}")
print(f"成功率：{metrics['success_rate']}%")
print(f"平均响应：{metrics['avg_processing_time_ms']}ms")

# 获取缓存统计
cache_stats = skill.get_cache_stats()
print(f"缓存命中率：{cache_stats['hit_rate']}%")
```

### 4. 自定义插件

```python
from plugins.base import Plugin

class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    
    def pre_render(self, content):
        return content.upper()
    
    def post_render(self, content):
        return content + " [END]"

# 注册插件
skill.formatter.register_plugin(MyPlugin())
```

## 最佳实践

### 1. 消息长度控制

```python
# 长消息自动分割
result = skill.format_message(long_message, platform="telegram")

for i, part in enumerate(result.parts):
    print(f"部分 {i+1}: {part}")
```

### 2. 错误处理

```python
try:
    result = skill.format_message(message, platform="telegram")
    if not result.success:
        print(f"错误：{result.error}")
except Exception as e:
    print(f"异常：{e}")
```

### 3. 缓存管理

```python
# 清空缓存（配置变更后）
skill.clear_cache()

# 检查缓存状态
stats = skill.get_cache_stats()
if stats['hit_rate'] < 50:
    print("缓存命中率低，考虑调整配置")
```

### 4. 批量处理

```python
messages = ["消息 1", "消息 2", "消息 3"]

for msg in messages:
    result = skill.format_message(msg, platform="discord")
    # 发送到 Discord
    send_to_discord(result.content)
```

## 常见问题

### Q: 如何选择输出格式？

A: 让系统自动选择：

```python
result = skill.format_message(message, platform="discord")
# 自动选择 Markdown
```

或手动指定：

```python
result = skill.format_message(
    message,
    platform="api",
    output_format="json"
)
```

### Q: 如何处理超长消息？

A: 系统自动分割：

```python
result = skill.format_message(long_message, platform="telegram")

# result.parts 包含所有分片
for part in result.parts:
    send_message(part)
```

### Q: 如何自定义 Emoji？

A: 使用 Emoji 插件：

```python
from plugins.emoji import EmojiPlugin

emoji_plugin = skill.formatter.renderer.plugins[0]
emoji_plugin.add_emoji(":my_emoji:", "🎯")
```

### Q: 性能如何优化？

A: 启用缓存：

```python
skill = MessageFormatterSkill({
    'cache': {
        'enabled': True,
        'ttl': 120,
        'maxSize': 2000
    }
})
```

---

更多高级用法请参考 [API 参考](api-reference.md)
