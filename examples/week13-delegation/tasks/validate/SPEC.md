Add input validation to apply_discount() in discount.py. Raise ValueError if percent
is outside 0..100 inclusive, or if price is negative. Keep existing behaviour for
valid input. `python3 test_discount.py` must print OK.
