devsize.sh breaks on any filename containing a space: it splits "beta gamma.log" into
two entries and reports the wrong sizes. Fix the quoting and iteration so filenames with
spaces are handled correctly. Keep the output format exactly "<name>: <bytes>", one line
per file. Run `sh test_devsize.sh` — it must print OK.
