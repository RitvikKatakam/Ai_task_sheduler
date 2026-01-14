def generate_summary(tasks):
    """Return a short, human-friendly summary for the provided tasks list."""
    if not tasks:
        return "No tasks available."
    if isinstance(tasks, list):
        top = tasks[0].get("raw", "") if tasks else ""
        return f"YOU HAVE {len(tasks)} TASK(S). Top: \"{top}\". Focus on completing it before moving to the next one."
    return "No tasks available."