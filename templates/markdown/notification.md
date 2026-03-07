{% if priority == 'urgent' %}# 🔴 紧急通知{% elif priority == 'high' %}# 🟠 重要通知{% elif priority == 'normal' %}# 🔵 通知{% else %}# ⚪ 通知{% endif %}

{{ message }}

---

*时间：{{ timestamp }}*
