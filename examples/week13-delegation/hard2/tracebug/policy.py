import settings

def retry_limit():
    return int(settings.get("retries"))

def is_verbose():
    # A configured value of "0" must mean off.
    return bool(settings.get("verbose"))
