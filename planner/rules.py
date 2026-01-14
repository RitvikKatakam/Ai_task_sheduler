def rule_score(task):
    score = 0
    if task['priority'] == 'high':
        score += 3
    if task("date"):
        score += 2
    return score
