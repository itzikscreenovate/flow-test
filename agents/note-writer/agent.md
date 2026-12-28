---
format_version: 1
name: note-writer
purpose: Reads a short text, says what kind of text it is, and leaves a note about it in a file.
harness: {name: claude-code, tools: [Read, Write]}
input:
  schema: schemas/input.json
output:
  schema: schemas/output.json
  files:
    analysis: {media_type: text/markdown, max_size: 64KiB, required: true}
template: agent@1.0.0
---
You get a title and a short text. Say what kind of text it is and what it is about, and write a note of a few lines about it into the file analysis. Change nothing outside your own folder.
