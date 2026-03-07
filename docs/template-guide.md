# 模版指南

## 模版语法

本系统使用 Jinja2 模版引擎，支持完整的 Jinja2 语法。

### 基本语法

```jinja2
{# 注释 #}

{{ variable }}          {# 变量输出 #}
{{ user.name }}         {# 属性访问 #}
{{ items[0] }}          {# 列表索引 #}

{% if condition %}      {# 条件语句 #}
    内容
{% endif %}

{% for item in items %} {# 循环 #}
    {{ item }}
{% endfor %}
```

## 内置模版

### 任务类模版

#### task_complete

任务完成通知。

**变量**:
- `task_name`: 任务名称
- `completion_time`: 完成时间
- `duration`: 耗时
- `result`: 结果

**示例**:
```python
skill.render_template("task_complete", {
    "task_name": "项目开发",
    "completion_time": "2026-03-08 14:00",
    "duration": "2 小时",
    "result": "成功交付"
})
```

#### task_progress

任务进度更新。

**变量**:
- `task_name`: 任务名称
- `progress`: 进度百分比
- `current_step`: 当前步骤
- `total_steps`: 总步骤数
- `eta`: 预计完成时间

### 告警类模版

#### error_alert

错误告警通知。

**变量**:
- `error_type`: 错误类型
- `error_message`: 错误信息
- `timestamp`: 时间戳
- `context`: 上下文

### 状态类模版

#### status_summary

状态汇总报告。

**变量**:
- `title`: 标题
- `items`: 项目列表
- `summary`: 汇总
- `timestamp`: 时间戳

### 通知类模版

#### notification

通用通知。

**变量**:
- `title`: 标题
- `message`: 消息内容
- `priority`: 优先级 (urgent/high/normal/low)
- `timestamp`: 时间戳

### 自定义模版

#### custom

自定义模版，只接受 `content` 变量。

## 自定义模版

### 1. 创建模版文件

在 `templates/` 目录下创建：

```
templates/
├── text/
│   └── my_template.txt
├── markdown/
│   └── my_template.md
├── html/
│   └── my_template.html
└── json/
    └── my_template.json
```

### 2. 编写模版内容

**text/my_template.txt**:
```
通知：{{ title }}

{{ content }}

时间：{{ timestamp }}
```

**markdown/my_template.md**:
```markdown
# {{ title }}

{{ content }}

---

*发布时间：{{ timestamp }}*
```

**html/my_template.html**:
```html
<div class="notification">
  <h2>{{ title }}</h2>
  <p>{{ content }}</p>
  <small>{{ timestamp }}</small>
</div>
```

**json/my_template.json**:
```json
{
  "title": "{{ title }}",
  "content": "{{ content }}",
  "timestamp": "{{ timestamp }}"
}
```

### 3. 使用自定义模版

```python
# 渲染自定义模版
content = skill.render_template("my_template", {
    "title": "重要通知",
    "content": "这是内容",
    "timestamp": "2026-03-08 14:00"
})

# 或使用模版格式化
result = skill.format_with_template(
    template_name="my_template",
    context={...},
    platform="telegram"
)
```

## 内置过滤器

系统提供以下 Jinja2 过滤器：

### 文本处理

- `truncate`: 截断文本
  ```jinja2
  {{ text | truncate(100) }}
  ```

- `ellipsis`: 添加省略号
  ```jinja2
  {{ text | ellipsis(50) }}
  ```

- `word_count`: 单词计数
  ```jinja2
  {{ text | word_count }}
  ```

- `char_count`: 字符计数
  ```jinja2
  {{ text | char_count }}
  ```

### 格式化

- `format_date`: 格式化日期
  ```jinja2
  {{ date | format_date('%Y-%m-%d') }}
  ```

- `format_time`: 格式化时间
  ```jinja2
  {{ time | format_time('%H:%M') }}
  ```

- `to_json`: 转换为 JSON
  ```jinja2
  {{ data | to_json }}
  ```

- `escape_html`: HTML 转义
  ```jinja2
  {{ text | escape_html }}
  ```

### 列表处理

- `join_with`: 连接列表
  ```jinja2
  {{ items | join_with(', ') }}
  ```

- `split_lines`: 分割为行
  ```jinja2
  {{ text | split_lines }}
  ```

## 内置测试函数

- `empty`: 测试是否为空
  ```jinja2
  {% if value is empty %}...{% endif %}
  ```

- `numeric`: 测试是否为数字
  ```jinja2
  {% if value is numeric %}...{% endif %}
  ```

- `url`: 测试是否为 URL
  ```jinja2
  {% if text is url %}...{% endif %}
  ```

## 全局函数

- `now()`: 当前日期时间
  ```jinja2
  {{ now() | format_datetime() }}
  ```

- `current_timestamp()`: 当前时间戳
  ```jinja2
  {{ current_timestamp() }}
  ```

- `uuid()`: 生成 UUID
  ```jinja2
  {{ uuid() }}
  ```

## 模版热重载

模版支持热重载，修改后自动生效：

```python
# 手动重新加载
skill.template_manager.reload()
```

## 模版最佳实践

### 1. 使用默认值

```jinja2
标题：{{ title | default('默认标题') }}
```

### 2. 条件显示

```jinja2
{% if priority == 'urgent' %}
🔴 紧急
{% endif %}
```

### 3. 循环列表

```jinja2
{% for item in items %}
- {{ item }}
{% endfor %}
```

### 4. 使用过滤器

```jinja2
{{ content | truncate(200) | escape_html }}
```

---

更多模版示例请参考 `templates/` 目录
