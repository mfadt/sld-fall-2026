The three functions in report.py duplicate the same name/email formatting. Extract the
shared formatting into one helper function and have all three call it. Output for every
function must stay byte-identical. The word `.title()` must appear exactly once in the
file when you are done. `python3 test_report.py` must print OK.
