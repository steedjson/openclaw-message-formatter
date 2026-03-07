# 📊 任务进度更新

**任务名称**: {{ task_name }}

**进度**: `{{ progress }}%`

**步骤**: {{ current_step }} / {{ total_steps }}

**预计完成**: {{ eta }}

---

{% if progress < 100 %}
> 💪 任务进行中...
{% else %}
> 🎯 任务即将完成！
{% endif %}
