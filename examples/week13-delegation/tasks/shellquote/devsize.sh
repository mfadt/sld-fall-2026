#!/bin/sh
# Print "<name>: <bytes>" for every file in the given directory, one per line,
# sorted by name. Used to inventory a device's data partition.
dir=$1
for f in $(ls $dir); do
    size=$(stat -c %s $dir/$f)
    echo $f: $size
done
