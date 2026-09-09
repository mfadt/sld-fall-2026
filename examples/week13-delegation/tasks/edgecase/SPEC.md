stats.py crashes on an empty list. Make mean([]) return None, and make summary([])
return {"n": 0, "mean": None, "max": None}. Non-empty behaviour must not change.
`python3 test_stats.py` must print OK.
