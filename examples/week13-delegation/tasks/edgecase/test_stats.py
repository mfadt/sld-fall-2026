from stats import mean, summary
assert mean([1, 2, 3]) == 2
assert mean([]) is None
assert summary([1, 2, 3]) == {"n": 3, "mean": 2, "max": 3}
assert summary([]) == {"n": 0, "mean": None, "max": None}
print("OK")
