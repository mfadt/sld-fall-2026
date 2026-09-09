`page()` in paginate.py is documented as taking a 1-indexed page number, but page 1
returns the second page of results. Fix the indexing so page 1 is the first page.
Do not change the function signature. `python3 test_paginate.py` must print OK.
