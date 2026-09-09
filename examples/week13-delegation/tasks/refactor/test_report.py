import report, inspect
u = {"name": "  ada LOVELACE ", "email": "  Ada@Example.COM "}
assert report.format_user(u)  == "USER: Ada Lovelace <ada@example.com>"
assert report.format_admin(u) == "ADMIN: Ada Lovelace <ada@example.com>"
assert report.format_guest(u) == "GUEST: Ada Lovelace <ada@example.com>"
src = inspect.getsource(report)
assert src.count(".title()") == 1, f"name formatting still duplicated: {src.count('.title()')} copies"
print("OK")
