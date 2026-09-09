from counter import Counter
a = Counter()
b = Counter()
a.record("hit", 0); a.record("hit", 10); a.record("miss", 20)
b.record("hit", 0)
# The whole point: two counters must not share state.
assert a.total("hit") == 2, a.total("hit")
assert b.total("hit") == 1, b.total("hit")
assert a.total("miss") == 1 and b.total("miss") == 0
# Windows are per-instance too.
a.configure(5); b.configure(100)
assert a.rate("hit", 12) == 1, a.rate("hit", 12)      # only the t=10 event is within 5
assert b.rate("hit", 12) == 1
a.reset()
assert a.total("hit") == 0 and b.total("hit") == 1
# Default window is still 60 for a fresh counter.
c = Counter(); c.record("x", 0)
assert c.rate("x", 59) == 1 and c.rate("x", 61) == 0
print("OK")
