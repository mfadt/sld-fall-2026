`report.render(["a","b"])` is emitting a verbose header even though verbose is
configured off. Find the actual cause and fix it there — do not special-case the
symptom in report.py. Behaviour when verbose is genuinely on must be preserved.
`python3 test_report.py` must print OK.
