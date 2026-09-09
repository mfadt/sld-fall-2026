Implement the Pairing state machine in pairing.py.

States: idle, scanning, pairing, paired. A new Pairing starts in `idle`, exposes the
current state as `.state`, and `.handle(event)` applies an event and returns the new
state (always a string).

Transitions — any event not listed for the current state leaves the state unchanged:
  idle     + scan    -> scanning
  scanning + found   -> pairing
  scanning + timeout -> idle
  pairing  + accept  -> paired
  pairing  + reject  -> idle
  pairing  + timeout -> idle
  paired   + unpair  -> idle

It also counts pairing attempts in `.attempts`, an integer starting at 0, incremented
each time the machine ENTERS the `pairing` state (that is, once per attempt to pair,
whether or not the attempt is later accepted). `python3 test_pairing.py` must print OK.
