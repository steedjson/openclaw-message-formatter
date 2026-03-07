# 插件指南

## 插件系统概述

插件系统允许您扩展消息格式化器的功能，无需修改核心代码。

## 内置插件

### 1. Emoji 插件

**功能**: Emoji 映射和渲染

**使用示例**:
```python
from plugins.emoji import EmojiPlugin

emoji_plugin = EmojiPlugin()

# 使用内置 Emoji
message = "任务 :success: 完成 :party:"
# 输出：任务 ✅ 完成 🎉

# 添加自定义 Emoji
emoji_plugin.add_emoji(":rocket:", "🚀")
emoji_plugin.add_emoji(":fire:", "🔥")
```

**配置**:
```python
emoji_plugin = EmojiPlugin({
    'style': 'default',  # 样式风格
    'platform': 'telegram'  # 目标平台
})
```

### 2. 进度条插件

**功能**: 生成进度条

**使用示例**:
```python
from plugins.progress import ProgressPlugin

progress_plugin = ProgressPlugin()

# 生成进度条
bar = progress_plugin.generate_progress_bar(75)
# 输出：[███████████████░░░░] 75%

# 生成步骤进度
step_progress = progress_plugin.generate_step_progress(3, 5)
# 输出：[████████████░░░░░░░░] 60%

# 使用不同样式
bar = progress_plugin.generate_progress_bar(50, style='emoji')
# 输出：🟩🟩🟩🟩🟩⬜⬜⬜⬜⬜ 50%
```

**可用样式**:
- `default`: █░
- `square`: ■□
- `circle`: ●○
- `line`: ▓░
- `emoji`: 🟩⬜
- `simple`: #-

### 3. 表格插件

**功能**: 渲染表格

**使用示例**:
```python
from plugins.table import TablePlugin

table_plugin = TablePlugin()

headers = ["姓名", "年龄", "城市"]
rows = [
    ["张三", "25", "北京"],
    ["李四", "30", "上海"],
    ["王五", "28", "广州"]
]

table = table_plugin.render_table(headers, rows)
```

**输出**:
```
┌──────┬──────┬──────┐
│ 姓名 │ 年龄 │ 城市 │
├──────┼──────┼──────┤
│ 张三 │ 25   │ 北京 │
│ 李四 │ 30   │ 上海 │
│ 王五 │ 28   │ 广州 │
└──────┴──────┴──────┘
```

**可用样式**:
- `ascii`: +--|
- `box`: ┌─│ (默认)
- `double`: ═║
- `rounded`: ╭─│
- `markdown`: |---|

### 4. 代码插件

**功能**: 代码高亮和格式化

**使用示例**:
```python
from plugins.code import CodePlugin

code_plugin = CodePlugin()

# 处理 Markdown 代码块
message = """
```python
def hello():
    print("Hello!")
```
"""

formatted = code_plugin.pre_render(message)
```

**支持的语言**:
Python, JavaScript, TypeScript, Java, C++, Go, Rust, Ruby, PHP, Swift, Kotlin, Shell, SQL, HTML, CSS, JSON, XML, YAML, Markdown

## 开发自定义插件

### 1. 创建插件类

```python
from plugins.base import Plugin

class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    description = "我的自定义插件"
    author = "你的名字"
    
    def __init__(self, config=None):
        super().__init__(config)
        # 初始化配置
        self.priority = 5  # 优先级
    
    def pre_render(self, content: str) -> str:
        """渲染前处理"""
        # 在这里处理内容
        return content.upper()  # 示例：转换为大写
    
    def post_render(self, content: str) -> str:
        """渲染后处理"""
        return content + " [END]"
    
    def on_load(self):
        """插件加载时调用"""
        print(f"{self.name} 已加载")
    
    def on_unload(self):
        """插件卸载时调用"""
        print(f"{self.name} 已卸载")
```

### 2. 注册插件

```python
from skill import MessageFormatterSkill

skill = MessageFormatterSkill()

# 创建插件实例
my_plugin = MyPlugin()

# 注册插件
skill.formatter.register_plugin(my_plugin)
```

### 3. 使用插件

```python
result = skill.format_message("hello world")
# 输出：HELLO WORLD [END]
```

## 插件生命周期

```
创建 → on_load() → pre_render() → post_render() → on_unload() → 销毁
```

### on_load()

插件加载时调用，用于初始化资源。

### on_unload()

插件卸载时调用，用于清理资源。

### pre_render()

在消息渲染前调用，用于预处理内容。

### post_render()

在消息渲染后调用，用于后处理内容。

## 插件配置

```python
plugin = MyPlugin({
    'option1': 'value1',
    'option2': 'value2'
})

# 或动态配置
plugin.configure({
    'option3': 'value3'
})
```

## 插件优先级

优先级决定插件执行顺序，数字越大越先执行：

```python
class HighPriorityPlugin(Plugin):
    priority = 10  # 高优先级

class LowPriorityPlugin(Plugin):
    priority = 1  # 低优先级
```

## 插件管理

### 列出插件

```python
plugins = skill.formatter.renderer.plugins
for plugin in plugins:
    info = plugin.get_info()
    print(f"{info.name} v{info.version}")
```

### 启用/禁用插件

```python
plugin.enable()
plugin.disable()
```

### 移除插件

```python
skill.formatter.renderer.plugins.remove(plugin)
```

## 最佳实践

### 1. 错误处理

```python
def pre_render(self, content: str) -> str:
    try:
        # 处理逻辑
        return processed_content
    except Exception as e:
        print(f"Plugin error: {e}")
        return content  # 失败时返回原始内容
```

### 2. 性能考虑

```python
# 缓存计算结果
from functools import lru_cache

@lru_cache(maxsize=100)
def expensive_operation(data):
    return process(data)
```

### 3. 平台适配

```python
def post_render(self, content: str) -> str:
    if self.platform == 'telegram':
        # Telegram 特定处理
        pass
    elif self.platform == 'wechat':
        # WeChat 特定处理
        pass
    return content
```

## 插件市场（未来）

计划中的插件市场功能：
- 插件发现
- 一键安装
- 版本管理
- 用户评分

---

贡献你的插件到 GitHub 仓库！
