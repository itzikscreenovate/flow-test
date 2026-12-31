---
format_version: 1
name: ticket-commenter
purpose: Writes a comment on a ticket of the made-up Jira with a small program. No model works here.
harness: {name: command, command: [python3, ../inputs/skills/call-a-tool/scripts/call_tool.py, comment]}
input:
  schema: schemas/input.json
output:
  schema: schemas/output.json
template: agent@1.0.0
---
A program does the whole work: the script call_tool.py of the skill call-a-tool. Nobody reads this text.
