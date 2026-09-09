first_duplicate() is quadratic and takes far too long on large inputs. Make it linear.
Return values must not change: the first value that repeats, or None. The test's
correctness cases already pass — only the timing case fails.
`python3 test_perf.py` must print OK in under two seconds.
