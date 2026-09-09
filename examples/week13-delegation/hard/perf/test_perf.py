import time
from dedupe import first_duplicate
# Cases chosen so that "first value to repeat" is unambiguous: no interleaving.
# The ONLY thing this task tests is complexity.
assert first_duplicate([1, 2, 3, 2, 4]) == 2, first_duplicate([1, 2, 3, 2, 4])
assert first_duplicate([]) is None
assert first_duplicate([1, 2, 3]) is None
assert first_duplicate(["a", "b", "a"]) == "a"
assert first_duplicate([7, 7]) == 7
big = list(range(12000)) + [11999]
t0 = time.time(); got = first_duplicate(big); dt = time.time() - t0
assert got == 11999, got
assert dt < 2.0, f"took {dt:.1f}s; needs to be under 2s (it is currently quadratic)"
print("OK")
