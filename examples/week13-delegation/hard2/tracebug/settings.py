_RAW = {"retries": "3", "verbose": "0", "timeout": "30"}

def get(name):
    """Return the configured value for `name`, or None."""
    return _RAW.get(name)
