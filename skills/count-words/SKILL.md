---
name: count-words
description: >-
  Counts the words and lines of a text. Use it when somebody asks how long a text is.
license: CC0-1.0
compatibility: The script needs Python 3.10 or newer, and no package.
metadata:
  version: 1.0.0
  requires: python3
allowed-tools: Read Bash
---
# Count words

1. Put the text into a file.
2. Run the script:

   ```sh
   python3 scripts/count.py text.txt
   ```

   It prints the number of words and the number of lines, one after the other.
3. Give both numbers back. Do not guess them.
