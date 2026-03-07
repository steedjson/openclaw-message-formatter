# API 参考

## MessageFormatterSkill

主类，提供所有格式化功能。

### 初始化

```python
from skill import MessageFormatterSkill

skill = MessageFormatterSkill(config={
    'cache': {
        'enabled': True,
        'ttl': 60,
        'maxSize': 1000
    },
    'plugins': {
        'emoji': {'enabled': True},
        'progress': {'enabled': True}
    }
})
```

### 方法

#### format_message(message, platform, output_format, options)

格式化消息。

**参数**:
- `message` (str): 原始消息
- `platform` (str, optional): 目标平台
- `output_format` (str, optional): 输出格式
- `options` (dict, optional): 额外选项

**返回**: `FormatResult`

**示例**:
```python
result = skill.format_message(
    message="Hello!",
    platform="telegram",
    output_format="text"
)
```

#### render_template(template_name, context)

渲染模版。

**参数**:
- `template_name` (str): 模版名称
- `context` (dict): 渲染上下文

**返回**: `str`

**示例**:
```python
content = skill.render_template("task_complete", {
    "task_name": "测试",
    "completion_time": "2026-03-08"
})
```

#### format_with_template(template_name, context, platform, output_format)

使用模版格式化。

**参数**:
- `template_name` (str): 模版名称
- `context` (dict): 渲染上下文
- `platform` (str, optional): 目标平台
- `output_format` (str, optional): 输出格式

**返回**: `FormatResult`

#### list_templates(category, format)

列出模版。

**参数**:
- `category` (str, optional): 分类过滤
- `format` (str, optional): 格式过滤

**返回**: `list[TemplateInfo]`

#### get_metrics()

获取性能指标。

**返回**: `dict`

```python
{
    'total_requests': 100,
    'successful_requests': 98,
    'failed_requests': 2,
    'success_rate': 98.0,
    'avg_processing_time_ms': 15.5,
    'min_processing_time_ms': 5.2,
    'max_processing_time_ms': 45.8
}
```

#### get_cache_stats()

获取缓存统计。

**返回**: `dict`

```python
{
    'total_entries': 50,
    'max_size': 1000,
    'usage_percent': 5.0,
    'total_hits': 500,
    'total_misses': 50,
    'hit_rate': 90.91,
    'evictions': 0,
    'expirations': 10
}
```

#### clear_cache()

清空缓存。

#### get_supported_platforms()

获取支持的平台列表。

**返回**: `list[str]`

#### get_supported_formats()

获取支持的格式列表。

**返回**: `list[str]`

---

## FormatResult

格式化结果类。

### 属性

- `content` (str): 格式化后的内容
- `format` (str): 输出格式
- `platform` (str): 目标平台
- `success` (bool): 是否成功
- `error` (str, optional): 错误信息
- `processing_time_ms` (float): 处理时间
- `parts` (list[str]): 消息分片
- `metadata` (MessageMetadata, optional): 元数据

### 示例

```python
result = skill.format_message("Hello!")

if result.success:
    print(result.content)
    print(f"耗时：{result.processing_time_ms}ms")
    if len(result.parts) > 1:
        print(f"分片数：{len(result.parts)}")
else:
    print(f"错误：{result.error}")
```

---

## MessageMetadata

消息元数据类。

### 属性

- `content` (str): 消息内容
- `title` (str, optional): 标题
- `author` (str, optional): 作者
- `timestamp` (datetime, optional): 时间戳
- `tags` (list[str]): 标签
- `priority` (str): 优先级
- `category` (str, optional): 分类
- `extra` (dict): 额外数据

---

## PlatformType

平台类型枚举。

### 值

- `TELEGRAM`: "telegram"
- `WECHAT`: "wechat"
- `DISCORD`: "discord"
- `SLACK`: "slack"
- `WEB`: "web"
- `API`: "api"

---

## OutputFormat

输出格式枚举。

### 值

- `TEXT`: "text"
- `MARKDOWN`: "markdown"
- `HTML`: "html"
- `JSON`: "json"

---

## 平台适配器

### TelegramAdapter

```python
from platforms.telegram import TelegramAdapter

adapter = TelegramAdapter({'parse_mode': 'markdown'})
result = adapter.adapt(content)
```

### WeChatAdapter

```python
from platforms.wechat import WeChatAdapter

adapter = WeChatAdapter({'link_display': 'short'})
result = adapter.adapt(content)
```

### DiscordAdapter

```python
from platforms.discord import DiscordAdapter

adapter = DiscordAdapter({'use_embeds': True})
result = adapter.adapt(content)
```

### SlackAdapter

```python
from platforms.slack import SlackAdapter

adapter = SlackAdapter({'use_blocks': True})
result = adapter.adapt(content)
```

### WebAdapter

```python
from platforms.web import WebAdapter

adapter = WebAdapter({'theme': 'dark'})
result = adapter.adapt(content)
```

### APIAdapter

```python
from platforms.api import APIAdapter

adapter = APIAdapter({'version': 'v1'})
result = adapter.adapt(content)
```

---

## 插件 API

### Plugin 基类

```python
from plugins.base import Plugin

class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    description = "描述"
    author = "作者"
    
    def pre_render(self, content: str) -> str:
        pass
    
    def post_render(self, content: str) -> str:
        pass
    
    def on_load(self):
        pass
    
    def on_unload(self):
        pass
```

### PluginManager

```python
from plugins.base import PluginManager

manager = PluginManager()
manager.register(plugin)
manager.unregister("plugin_name")
manager.enable("plugin_name")
manager.disable("plugin_name")
```

---

## 错误处理

### 常见错误

```python
try:
    result = skill.format_message(message, platform="telegram")
    if not result.success:
        print(f"格式化失败：{result.error}")
except Exception as e:
    print(f"异常：{e}")
```

### 错误类型

- `TemplateRenderError`: 模版渲染错误
- `ValidationError`: 验证错误
- `PlatformError`: 平台错误

---

## 示例代码

### 完整示例

```python
from skill import MessageFormatterSkill

# 创建实例
skill = MessageFormatterSkill()

# 格式化消息
message = """# 项目更新

@[张三] [2026-03-08 14:00] [!!!]

[分类：项目]

项目进展顺利 #项目 #进度

- 完成模块 A
- 进行中：模块 B"""

result = skill.format_message(
    message=message,
    platform="discord",
    output_format="markdown"
)

if result.success:
    print(f"格式化成功！")
    print(f"内容：{result.content}")
    print(f"平台：{result.platform}")
    print(f"格式：{result.format}")
    print(f"耗时：{result.processing_time_ms}ms")
    
    # 发送分片
    for i, part in enumerate(result.parts):
        print(f"\n--- 分片 {i+1} ---")
        print(part)
else:
    print(f"格式化失败：{result.error}")

# 查看指标
metrics = skill.get_metrics()
print(f"\n性能指标：{metrics}")
```

---

更多示例请参考项目仓库和测试文件。
