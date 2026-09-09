counter.py keeps all its state in module-level globals, so two users of it corrupt each
other. Convert it into a class named `Counter` with the same five operations as methods
(configure, record, total, rate, reset). Every piece of state — counts, events, and the
window — must live on the instance, so two Counter objects are fully independent. The
default window stays 60. Behaviour of each operation is otherwise unchanged.
`python3 test_counter.py` must print OK.
