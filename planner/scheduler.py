from datetime import datetime, timedelta


def priority_score(p):
    return {"low": 1, "medium": 2, "high": 3}.get(p.lower() if isinstance(p, str) else p, 0)


def _parse_due_field(task):
    """Return a datetime object if a task has a due date/time in either
    `due_date` (YYYY-MM-DD) or `due_datetime` (ISO datetime or date string).
    """
    for key in ("due_datetime", "due_date"):
        val = task.get(key)
        if not val:
            continue
        # If it's already a datetime-like object, return it
        if hasattr(val, "timetuple"):
            return val
        # Try ISO datetime
        try:
            return datetime.fromisoformat(val)
        except Exception:
            pass
        # Try YYYY-MM-DD
        try:
            return datetime.strptime(val, "%Y-%m-%d")
        except Exception:
            pass
    return None


def heuristic(task):
    # Priority score
    priority_value = task.get("priority", "low")
    priority_points = priority_score(priority_value)

    # Urgency based on due date/datetime
    urgency = 0
    due_dt = _parse_due_field(task)

    if due_dt:
        try:
            days_until_due = (due_dt - datetime.now()).days

            if days_until_due <= 0:
                urgency = 3  # Overdue or due today
            elif days_until_due <= 2:
                urgency = 2  # Due in 1-2 days
            elif days_until_due <= 7:
                urgency = 1  # Due in 3-7 days
        except Exception:
            urgency = 1

    return priority_points + urgency


def schedule(tasks):
    """Return tasks sorted by heuristic (higher score first)."""
    return sorted(tasks, key=lambda t: heuristic(t), reverse=True)
