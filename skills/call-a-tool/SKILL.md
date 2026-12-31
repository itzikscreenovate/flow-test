---
name: call-a-tool
description: >-
  Calls one tool of the made-up Jira with a small program, without a model. Use it as the command of an agent that only reads a ticket or only writes a comment.
license: CC0-1.0
compatibility: The script needs Python 3.10 or newer, and no package.
metadata:
  version: 1.0.0
  requires: python3
allowed-tools: made-up-jira/get_issue made-up-jira/add_comment
---
# Call a tool without a model

An agent whose harness is a command starts the script itself. It works in the folder `workspace`, beside `inputs`:

```yaml
harness: {name: command, command: [python3, ../inputs/skills/call-a-tool/scripts/call_tool.py, read]}
```

- `read` calls `get_issue` with the `issue` of `inputs/input.json`, and gives its summary, its status and how many comments it has.
- `comment` calls `add_comment` with `issue` and `note`, twice on purpose: a step writes once, so the second call hears that nothing was written.

The server's version comes from `inputs/agent.json`, the agent as it was published. The result goes to `result.json`.

| What happens | What the script does |
|---|---|
| the tool says that it failed | a person is asked (`cannot_continue`), with the tool's words |
| the tool gateway refuses the call | the same, with the gateway's words |
| no answer | it calls again after 5 and 15 seconds, then ends with 1: the platform begins another attempt |
