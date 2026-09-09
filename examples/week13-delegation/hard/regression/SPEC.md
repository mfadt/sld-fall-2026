format_amount() renders negative amounts as "$-19.99". They must render as "-$19.99" —
sign first, then the dollar symbol. Positive formatting, zero, and large values must be
unchanged. `python3 test_money.py` must print OK.
