def mark_validation(quiz_mark):
    try:
        mark = int(quiz_mark)
    except (ValueError, TypeError):
        return "Invalid mark"

    if mark < 0 or mark > 100:
        return "Invalid mark"
    if mark >= 60:
        return "Pass"
    return "At risk"