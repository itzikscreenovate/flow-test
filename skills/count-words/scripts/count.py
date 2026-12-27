#!/usr/bin/env python3
"""Prints how many words and lines a file has. Usage: count.py <file>"""
import sys
from pathlib import Path

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: count.py <file>")
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    print(len(text.split()), len(text.splitlines()))
