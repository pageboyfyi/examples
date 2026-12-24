# How can I get notified when Codex finishes?

Private beta · Hosted sending requires an invitation. Keep PAGEBOY_SEND unset for a dry run.

Preview recipe · The full trigger still needs end-to-end verification.

A Python wrapper waits for codex exec to exit, then sends one summary. A successful exit only means the command completed. Check the report for test results.

Example notification: Codex finished. Review the result.

## Prompt

Dry run only. Do not enable live sending. Wrap my noninteractive Codex command. Notify me once when it exits, distinguish errors and preserve its exit code. Do not include output. Follow https://pageboy.fyi/cookbook/codex.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBOY_KEY in your secret manager and PAGEBOY_SEND=yes only for the trusted workflow. Unset PAGEBOY_SEND to disable alerts. Never share the key.

Save as finish.py. In a trusted project with Codex signed in, run python3 finish.py codex exec "Run the test suite and report the results." This runs a real agent task even in notification dry run. To test without an agent, use python3 finish.py python3 -m unittest instead.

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

import subprocess
if len(sys.argv) < 2:
    sys.exit("Supply a command to run")
env = os.environ.copy()
env.pop("PAGEBOY_KEY", None)
result = subprocess.run(sys.argv[1:], env=env)
page("Codex finished. Review the result." if result.returncode == 0
     else "Codex exited with an error.")
sys.exit(result.returncode)
```

## Troubleshooting

Use the wrapper for each run. It cannot see a task started in a separate desktop session. Check that codex is on PATH. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pageboy.fyi/cookbook.md) · [API guide](https://pageboy.fyi/docs.md)
