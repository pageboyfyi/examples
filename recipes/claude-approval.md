# How can I approve a Claude Code Bash request on my phone?

Prelaunch · Hosted sending is disabled. Keep PAGEBEEP_SEND unset for a dry run.

A PermissionRequest hook waits up to two minutes for one decision. Only an explicit Allow approves this run. Live mode sends the working directory and complete Bash input to Pagebeep. Use only with trusted projects and commands safe to share.

Example notification: Claude Code · Bash permission

## Prompt

Dry run only. Do not enable live sending. Show me how to install the opt-in Bash approval hook in a trusted location outside the project. Do not change permission rules or enable live sends. Test with a synthetic PermissionRequest and a harmless command. Follow https://pagebeep.fyi/cookbook/claude-approval.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts after launch, connect a browser, allow notifications and create a source. Set PAGEBEEP_KEY in your secret manager and PAGEBEEP_SEND=yes only for the trusted workflow. Unset PAGEBEEP_SEND to disable alerts. Never share the key.

Save the Python below as ~/.claude/pagebeep.py. Merge this entry into your user settings in ~/.claude/settings.json. Keep any unrelated hooks. Use a dedicated API source with interactive requests enabled. With PAGEBEEP_SEND unset the hook leaves local permission handling unchanged. Set PAGEBEEP_SEND=yes only when ready. Keep the source key out of the project and command line. Try a harmless command that needs permission first.

```json
{
  "hooks": {
    "PermissionRequest": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I \"$HOME/.claude/pagebeep.py\" hook",
            "timeout": 150
          }
        ]
      }
    ]
  }
}
```

## Example

```python
#!/usr/bin/env python3
"""Pagebeep decisions. No dependencies beyond Python 3."""
import argparse, json, os, re, sys, time, urllib.request

BASE = "https://api.pagebeep.fyi/v1/pages"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def call(path="", data=None, timeout=10):
    key = os.environ["PAGEBEEP_KEY"]
    req = urllib.request.Request(BASE + path, data, headers={
        "Authorization": "Bearer " + key,
        "User-Agent": "Pagebeep-Examples/1.0",
        "Content-Type": "application/json"})
    with urllib.request.build_opener(NoRedirect).open(req, timeout=timeout) as r:
        return json.load(r)

def ask(message, title, seconds):
    deadline = time.monotonic() + seconds
    created = call(data=json.dumps({
        "title": title, "message": message, "expires_in": seconds,
        "actions": [{"id": "allow", "label": "Allow", "confirm": True},
                    {"id": "deny", "label": "Deny"}]
    }).encode())
    if created.get("status") != "pending" or not re.fullmatch("[0-9a-f]{32}", created["page_id"]):
        return False
    path = "/" + created["page_id"]
    finished = False
    try:
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            wait = min(30, max(1, int(remaining)))
            answer = call(path + "/response?wait=" + str(wait), timeout=wait + 5)
            if answer.get("status") == "pending":
                continue
            finished = answer.get("status") in ("resolved", "cancelled", "expired")
            return (time.monotonic() < deadline and answer.get("status") == "resolved"
                    and answer.get("action") == "allow")
        return False
    finally:
        if not finished:
            try:
                call(path + "/cancel", b"", timeout=3)
            except Exception:
                pass

def permission():
    allowed = False
    try:
        event = json.load(sys.stdin)
        if event.get("hook_event_name") != "PermissionRequest" or event.get("tool_name") != "Bash":
            return
        if os.getenv("PAGEBEEP_SEND") != "yes":
            print("Dry run: no remote decision requested.", file=sys.stderr)
            return
        # Show all input fields as literal JSON. Never truncate a command.
        tool = event["tool_input"]
        if not isinstance(tool.get("command"), str) or not tool["command"].strip():
            raise ValueError()
        message = json.dumps({"cwd": event["cwd"], "Bash": tool}, indent=2, ensure_ascii=True)
        if len(message) <= 8000:
            allowed = ask(message, "Claude Code · Bash permission", 120)
    except (Exception, KeyboardInterrupt):
        print("No verified approval. Denying.", file=sys.stderr)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PermissionRequest",
          "decision": {"behavior": "allow" if allowed else "deny"}}}))

if __name__ == "__main__":
    if sys.argv[1:] == ["hook"]:
        permission()
    else:
        parser = argparse.ArgumentParser()
        parser.add_argument("command", choices=["ask"])
        parser.add_argument("message")
        parser.add_argument("--allow", action="store_true", help="Include Allow (default)")
        parser.add_argument("--deny", action="store_true", help="Include Deny (default)")
        parser.add_argument("--expires-in", type=int, default=300)
        args = parser.parse_args()
        if not 60 <= args.expires_in <= 3600:
            parser.error("Use 60 to 3600 seconds")
        try:
            ok = ask(args.message, "Approval requested", args.expires_in)
        except (Exception, KeyboardInterrupt):
            ok = False
        print("allow" if ok else "deny")
        sys.exit(0 if ok else 1)
```

## Troubleshooting

This hook applies only when Claude Code asks for Bash permission. Existing permission rules still apply. Live errors, timeout and cancellation deny. Remove the hook to return to local prompts. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pagebeep.fyi/cookbook.md) · [API guide](https://pagebeep.fyi/docs.md)
