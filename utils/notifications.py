from datetime import datetime, timedelta

def should_notify(task):
    if task.get("notified"):
        return False

    due = task.get("due_datetime")
    if not due:
        return False

    # 🔥 FIX: convert string → datetime
    if isinstance(due, str):
        due = datetime.fromisoformat(due)
        task["due_datetime"] = due  # update in memory

    reminder_time = due - timedelta(minutes=30)
    return datetime.now() >= reminder_time
