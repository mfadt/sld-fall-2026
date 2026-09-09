def first_duplicate(items):
    """Return the first value that appears more than once, or None."""
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j]:
                return items[i]
    return None
