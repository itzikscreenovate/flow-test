#!/usr/bin/env python3
"""Calls one tool of the made-up Jira through the pod's door for tools, and leaves the result of the step. No model, no package."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

INPUTS = os.path.join("..", "inputs")  # an agent works in the folder workspace
RESULT = os.path.join("..", "result.json")
DOOR = os.environ.get("TOOLS_URL", "http://127.0.0.1:4101")  # the pod adds the attempt's token there
SERVER = "made-up-jira"
WAITS = [5, 15]  # seconds before a call without an answer is made again
PATIENCE = 90  # seconds; the tool gateway gives a tool 60


class NoAnswer(Exception):
    """Nobody knows what became of the call."""


class Said(Exception):
    """The gateway, or the tool, said no: the same call again would hear the same."""


def read(name):
    with open(os.path.join(INPUTS, name), encoding="utf-8") as f:
        return json.load(f)


def leave(result):
    """Writes the result whole or not at all."""
    with open(RESULT + ".new", "w", encoding="utf-8") as f:
        json.dump({"format_version": 1, **result}, f, ensure_ascii=False)
    os.replace(RESULT + ".new", RESULT)


class Session:
    """One session of the tool protocol (MCP over HTTP) with a version of the server."""

    def __init__(self, version):
        self.url, self.id, self.number = f"{DOOR}/mcp/{SERVER}/{version}", None, 0
        self.http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.ask("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "call-a-tool", "version": "1.0.0"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def send(self, message):
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if self.id:
            headers["Mcp-Session-Id"] = self.id
        request = urllib.request.Request(self.url, json.dumps(message).encode(), headers, method="POST")
        try:
            with self.http.open(request, timeout=PATIENCE) as answer:
                self.id = answer.headers.get("Mcp-Session-Id") or self.id
                return answer.headers.get("Content-Type", ""), answer.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if '"error"' in body:  # the door and the gateway say why in the protocol's own form
                return "application/json", body
            raise NoAnswer(f"the door for tools answers {e.code}") from e
        except OSError as e:  # refused, broken off, or too late
            raise NoAnswer(f"no answer: {type(e).__name__}") from e

    def ask(self, method, params):
        self.number += 1
        kind, body = self.send({"jsonrpc": "2.0", "id": self.number, "method": method, "params": params})
        texts = [line[5:] for line in body.splitlines() if line.startswith("data:")] if kind.startswith("text/event-stream") else [body]
        for text in texts:
            try:
                said = json.loads(text)
            except ValueError:
                continue
            if isinstance(said, dict) and said.get("error"):
                error = said["error"]
                reason = (error.get("data") or {}).get("reason", "") if isinstance(error.get("data"), dict) else ""
                if reason in ("unavailable", "rate-limited") or error.get("code") == -32000:
                    raise NoAnswer(error.get("message", ""))
                raise Said(f"{error.get('message', '')} ({reason or error.get('code')})")
            if isinstance(said, dict) and said.get("id") == self.number and "result" in said:
                return said["result"]
        raise NoAnswer("an answer without a result")

    def call(self, tool, arguments):
        result = self.ask("tools/call", {"name": tool, "arguments": arguments})
        text = "\n".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if result.get("isError"):
            raise Said(f"{tool} says: {text}")
        return result.get("structuredContent") or {}, text


def patiently(work):
    """Does the work again, in a session of its own, while nobody answers. A comment is safe too: the tool gateway writes once in a step."""
    for wait in WAITS + [None]:
        began = time.monotonic()
        try:
            return work()
        except NoAnswer as e:
            print(f"after {time.monotonic() - began:.0f} s: {e}", flush=True)
            if wait is None:
                raise
            time.sleep(wait)


def main(what):
    given, version = read("input.json"), next(t["version"] for t in read("agent.json")["tools"] if t["server"] == SERVER)
    way = given.get("way", "")

    def reads():
        tool = "add_comment" if way == "another-tool" else "get_issue"  # the agent's published version names get_issue alone
        issue, _ = Session(version).call(tool, {"issue_key": given["issue"], **({"body": "no"} if way == "another-tool" else {})})
        return {"summary": issue["summary"], "status": issue["status"], "comments": len(issue.get("comments") or [])}

    def comments():
        session, words = Session(version), {"issue_key": given["issue"], "body": given["note"]}
        session.call("add_comment", words)
        _, again = session.call("add_comment", words)
        return {"commented": True, "second_call": again.splitlines()[0][:300] if again else ""}

    try:
        output = patiently({"read": reads, "comment": comments}[what])
    except NoAnswer:
        return 1  # the platform begins another attempt
    except Said as e:
        leave({"status": "cannot_continue", "summary": "The tool was not of use.", "tried": f"A program called {SERVER}, version {version}, for {given['issue']}."[:2000],
               "why": str(e)[:600], "needs": "Look at the ticket's key and at what the tool says; then have the step tried again, or stop the run."})
        return 0
    if way == "wrong-format":
        output = {"summary": 7}
    leave({"status": "done", "summary": "A program called the tool.", "output": output})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
