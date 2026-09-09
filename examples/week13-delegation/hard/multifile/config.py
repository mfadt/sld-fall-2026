def load_setting(name):
    """Look up a setting by name. Returns None if absent."""
    _SETTINGS = {"host": "localhost", "port": "8080", "debug": "false"}
    return _SETTINGS.get(name)
