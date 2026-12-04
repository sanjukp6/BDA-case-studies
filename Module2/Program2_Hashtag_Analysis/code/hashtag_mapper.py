#!/usr/bin/env python3
import re
import sys

for line in sys.stdin:
    hashtags = re.findall(r"#[A-Za-z0-9_]+", line)
    for tag in hashtags:
        print(f"{tag.lower()}\t1")
