#!/usr/bin/env python3
import sys

current_tower = None
total_drops = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    tower_id, count = line.split("\t", 1)
    try:
        count = int(count)
    except ValueError:
        continue

    if current_tower == tower_id:
        total_drops += count
    else:
        if current_tower is not None:
            print(f"{current_tower}\t{total_drops}")
        current_tower = tower_id
        total_drops = count

if current_tower is not None:
    print(f"{current_tower}\t{total_drops}")
