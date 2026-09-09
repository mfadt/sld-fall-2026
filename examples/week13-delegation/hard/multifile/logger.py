from config import load_setting

def verbose():
    return load_setting("debug") == "true"

def prefix():
    return "[DEBUG] " if verbose() else ""
