from slugify import slugify
assert slugify("Hello World") == "hello-world"
assert slugify("  Trailing  Spaces  ") == "trailing-spaces"
assert slugify("Punctuation! Is: Removed?") == "punctuation-is-removed"
assert slugify("Multiple---Dashes") == "multiple-dashes"
assert slugify("Numbers 123 stay") == "numbers-123-stay"
assert slugify("") == ""
print("OK")
