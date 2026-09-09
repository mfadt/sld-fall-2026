from config import load_setting
from server import bind_address
from logger import verbose, prefix
import inspect, config

assert load_setting("host", "x") == "localhost"
assert load_setting("missing", "fallback") == "fallback"
assert load_setting("missing", None) is None
assert bind_address() == "localhost:8080"
assert verbose() is False
assert prefix() == ""
sig = inspect.signature(config.load_setting)
assert len(sig.parameters) == 2, f"expected 2 parameters, got {list(sig.parameters)}"
assert list(sig.parameters)[1] == "default", "second parameter must be named 'default'"
print("OK")
