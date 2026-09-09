from paginate import page
ITEMS = list(range(1, 11))
assert page(ITEMS, 3, 1) == [1, 2, 3], page(ITEMS, 3, 1)
assert page(ITEMS, 3, 2) == [4, 5, 6], page(ITEMS, 3, 2)
assert page(ITEMS, 3, 4) == [10], page(ITEMS, 3, 4)
assert page(ITEMS, 5, 1) == [1, 2, 3, 4, 5]
print("OK")
