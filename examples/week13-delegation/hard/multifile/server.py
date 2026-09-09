from config import load_setting

def bind_address():
    return f"{load_setting('host')}:{load_setting('port')}"
