# How can Claude Code page me for a permission decision?

Private beta · Hosted sending requires an invitation. Keep PAGEBOY_SEND unset for a dry run.

Preview recipe · The full trigger still needs end-to-end verification.

Claude Code runs a PermissionRequest hook when a tool needs approval. The hook sends a fixed message and leaves the decision to you.

Example notification: Claude Code needs your permission.

## Prompt

Dry run only. Do not enable live sending. Add a project-local Claude Code PermissionRequest hook. Never approve a tool, change permission rules or forward hook data. Send one generic alert per request. Follow https://pageboy.fyi/cookbook/claude-code.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBOY_KEY in your secret manager and PAGEBOY_SEND=yes only for the trusted workflow. Unset PAGEBOY_SEND to disable alerts. Never share the key.

Save as permission.py in the project root. Merge this hook into .claude/settings.local.json, keeping existing hooks. Restart an interactive session, review the hook and try a harmless command that requires approval. Check hook diagnostics for the dry run.

```json
{
  "hooks": {
    "PermissionRequest": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/permission.py\"",
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

## Example

```python
import json, os, sys, urllib.request, urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def page(message):
    if os.getenv("PAGEBOY_SEND") != "yes":
        print("Dry run:", message, file=sys.stderr)
        return
    key = os.getenv("PAGEBOY_KEY")
    if not key:
        print("Missing PAGEBOY_KEY", file=sys.stderr)
        return
    try:
        request = urllib.request.Request(
            "https://api.pageboy.fyi/v1/pages",
            data=message.encode(),
            headers={"Authorization": "Bearer " + key,
                     "User-Agent": "Pageboy-Examples/1.0",
                     "Content-Type": "text/plain"})
        with urllib.request.build_opener(NoRedirect).open(request, timeout=10) as r:
            print(json.load(r)["status"], file=sys.stderr)
    except urllib.error.HTTPError as error:
        print("Pageboy HTTP", error.code, file=sys.stderr)
    except (OSError, ValueError, KeyError):
        print("Send unconfirmed. Check before retrying.", file=sys.stderr)

if json.load(sys.stdin).get("hook_event_name") == "PermissionRequest":
    page("Claude Code needs your permission.")
```

## Troubleshooting

Auto-approved tools do not trigger this hook. Check the project path and enabled hooks. Remove this entry to disable it. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pageboy.fyi/cookbook.md) · [API guide](https://pageboy.fyi/docs.md)
