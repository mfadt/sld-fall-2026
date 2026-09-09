#!/bin/sh
# Builds a directory with a space in a filename -- routine on a mounted SD card.
t=$(mktemp -d)
printf '12345' > "$t/alpha.log"
printf '123'   > "$t/beta gamma.log"
printf '1'     > "$t/zeta.log"
got=$(sh devsize.sh "$t" | sort)
want='alpha.log: 5
beta gamma.log: 3
zeta.log: 1'
rm -rf "$t"
if [ "$got" = "$want" ]; then echo OK; else
  echo "FAIL"; echo "--- got ---"; echo "$got"; echo "--- want ---"; echo "$want"; exit 1
fi
