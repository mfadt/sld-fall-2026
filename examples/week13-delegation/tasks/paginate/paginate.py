def page(items, per_page, page_number):
    """Return the items on the given 1-indexed page."""
    start = page_number * per_page
    end = start + per_page
    return items[start:end]
