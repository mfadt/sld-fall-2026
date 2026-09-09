import policy

def render(lines):
    out = []
    if policy.is_verbose():
        out.append(f"[verbose] retry limit is {policy.retry_limit()}")
    out.extend(lines)
    return "\n".join(out)
