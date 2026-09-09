import report, policy
assert policy.retry_limit() == 3
assert policy.is_verbose() is False, "verbose is configured as '0', which means off"
assert report.render(["a", "b"]) == "a\nb", repr(report.render(["a", "b"]))
import settings
settings._RAW["verbose"] = "1"
assert policy.is_verbose() is True
assert report.render(["a"]) == "[verbose] retry limit is 3\na"
settings._RAW["verbose"] = "0"
assert report.render(["a"]) == "a"
print("OK")
