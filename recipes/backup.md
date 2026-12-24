# How can Python alert me only when a backup fails?

Private beta · Hosted sending requires an invitation. Keep PAGEBOY_SEND unset for a dry run.

Your scheduler runs this wrapper around the backup command. Python sends a page only for a nonzero exit and preserves the result.

Example notification: Backup failed. Check the job log.

## Prompt

Dry run only. Do not enable live sending. Wrap my existing backup command. Page me only on failure, preserve its exit code and keep file names and logs private. Follow https://pageboy.fyi/cookbook/backup.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBOY_KEY in your secret manager and PAGEBOY_SEND=yes only for the trusted workflow. Unset PAGEBOY_SEND to disable alerts. Never share the key.

Save as backup_alert.py. Try python3 backup_alert.py python3 -c "exit(1)" and repeat with exit(0). Then prefix your scheduled backup command with python3 backup_alert.py. Use absolute paths in scheduled jobs.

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
try:
    result = subprocess.run(sys.argv[1:], env=env)
except OSError:
    page("Backup could not start.")
    sys.exit(1)
if result.returncode:
    page("Backup failed. Check the job log.")
sys.exit(result.returncode)
```

## Troubleshooting

If a failed backup stays silent, check its actual exit code and the scheduler’s environment. A scheduler that never starts cannot send an alert. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pageboy.fyi/cookbook.md) · [API guide](https://pageboy.fyi/docs.md)
