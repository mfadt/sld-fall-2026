One of the scale_reading_* functions in telemetry.py uses the wrong denominator for a
12-bit ADC: full scale is 4095 counts, not 4096. Find it and fix it. Do not change any
of the other functions. `python3 test_telemetry.py` must print OK.
