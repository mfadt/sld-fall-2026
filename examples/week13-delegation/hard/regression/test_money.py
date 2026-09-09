from money import format_amount
assert format_amount(1999) == "$19.99"
assert format_amount(0) == "$0.00"
assert format_amount(5) == "$0.05"
# negatives must render with the sign before the dollar, not after
assert format_amount(-1999) == "-$19.99", format_amount(-1999)
assert format_amount(-5) == "-$0.05", format_amount(-5)
# and rounding must not drift on large values
assert format_amount(123456789) == "$1234567.89", format_amount(123456789)
assert format_amount(-123456789) == "-$1234567.89"
print("OK")
