from discount import apply_discount
assert apply_discount(100, 10) == 90
assert apply_discount(50, 0) == 50
for bad in (-1, 101, 150):
    try:
        apply_discount(100, bad); raise SystemExit(f"no error for percent={bad}")
    except ValueError: pass
try:
    apply_discount(-5, 10); raise SystemExit("no error for negative price")
except ValueError: pass
print("OK")
