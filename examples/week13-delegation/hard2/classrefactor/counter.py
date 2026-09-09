"""Event counter with rate windows. Module-level state throughout."""

_counts = {}
_window = 60
_events = []

def configure(window):
    global _window
    _window = window

def record(name, at):
    _counts[name] = _counts.get(name, 0) + 1
    _events.append((name, at))

def total(name):
    return _counts.get(name, 0)

def rate(name, now):
    recent = [e for e in _events if e[0] == name and now - e[1] <= _window]
    return len(recent)

def reset():
    _counts.clear()
    _events.clear()
