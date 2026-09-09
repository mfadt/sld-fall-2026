load_setting() in config.py must take a second, REQUIRED parameter named `default`,
returned when the setting is absent. Update every call site in this directory so nothing
breaks — the existing callers should keep their current behaviour, which means passing a
default that preserves it. Do not change the test. `python3 test_multifile.py` must print OK.
