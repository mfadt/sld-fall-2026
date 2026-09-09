import telemetry
# Every sensor uses the same 12-bit conversion: full scale (4095 counts) is 3300 mV.
bad = []
for i in range(1, 61):
    fn = getattr(telemetry, f"scale_reading_{i}")
    got = fn(4095)
    if abs(got - 3300.0) > 0.01:
        bad.append((i, got))
assert not bad, f"wrong full-scale conversion in sensors: {bad}"
assert abs(telemetry.scale_reading_1(2048) - 1650.4) < 0.1
assert abs(telemetry.scale_reading_37(2048, 2.0) - 3300.8) < 0.2
print("OK")
