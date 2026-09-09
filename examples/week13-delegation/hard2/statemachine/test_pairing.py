from pairing import Pairing
def seq(events):
    p = Pairing(); out = []
    for e in events: out.append(p.handle(e))
    return out
assert Pairing().state == "idle"
assert seq(["scan"]) == ["scanning"]
assert seq(["scan", "found"]) == ["scanning", "pairing"]
assert seq(["scan", "found", "accept"]) == ["scanning", "pairing", "paired"]
assert seq(["scan", "found", "reject"]) == ["scanning", "pairing", "idle"]
assert seq(["scan", "timeout"]) == ["scanning", "idle"]
assert seq(["scan", "found", "timeout"]) == ["scanning", "pairing", "idle"]
assert seq(["scan", "found", "accept", "unpair"]) == ["scanning", "pairing", "paired", "idle"]
assert seq(["scan", "found", "accept", "found"]) == ["scanning", "pairing", "paired", "paired"]
assert seq(["accept"]) == ["idle"]
assert seq(["scan", "scan"]) == ["scanning", "scanning"]
assert seq(["scan", "found", "accept", "scan"]) == ["scanning", "pairing", "paired", "paired"]
p = Pairing()
for e in ["scan", "found", "accept"]: p.handle(e)
assert p.attempts == 1, p.attempts
q = Pairing()
for e in ["scan", "found", "reject", "scan", "found", "accept"]: q.handle(e)
assert q.attempts == 2, q.attempts
print("OK")
