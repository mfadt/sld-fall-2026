#!/bin/sh
gcc -Wall -o /tmp/test_ring test_ring.c ring.c 2>&1 && /tmp/test_ring
