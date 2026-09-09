ring_push() in ring.c accepts one element too many: a buffer of RING_SIZE should reject
a push when it already holds RING_SIZE items, but it currently allows RING_SIZE+1 and
corrupts the oldest entry. Fix the bounds check. Do not change ring.h or the test.
Run `sh run_test.sh` — it must print OK.
