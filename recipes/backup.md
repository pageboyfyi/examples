# How can Python alert me only when a backup fails?

Public beta · Hosted sending requires a Pagebeep account. Keep PAGEBEEP_SEND unset for a dry run.

Your scheduler runs this wrapper around the backup command. Python sends a page only for a nonzero exit and preserves the result.

Example notification: Backup failed. Check the job log.

## Prompt

Dry run only. Do not enable live sending. Wrap my existing backup command. Page me only on failure, preserve its exit code and keep file names and logs private. Follow https://pagebeep.fyi/cookbook/backup.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBEEP_KEY in your secret manager and PAGEBEEP_SEND=yes only for the trusted workflow. Unset PAGEBEEP_SEND to disable alerts. Never share the key.

Save as backup_alert.py. Try python3 backup_alert.py python3 -c "exit(1)" and repeat with exit(0). Then prefix your scheduled backup command with python3 backup_alert.py. Use absolute paths in scheduled jobs.

## Example

```python
import json, os, sys, urllib.request, urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def page(message):
    if os.getenv("PAGEBEEP_SEND") != "yes":
        print("Dry run:", message, file=sys.stderr)
        return
    key = os.getenv("PAGEBEEP_KEY")
    if not key:
        print("Missing PAGEBEEP_KEY", file=sys.stderr)
        return
    try:
        request = urllib.request.Request(
            "https://api.pagebeep.fyi/v1/pages",
            data=message.encode(),
            headers={"Authorization": "Bearer " + key,
                     "User-Agent": "Pagebeep-Examples/1.0",
                     "Content-Type": "text/plain"})
        with urllib.request.build_opener(NoRedirect).open(request, timeout=10) as r:
            print(json.load(r)["status"], file=sys.stderr)
    except urllib.error.HTTPError as error:
        print("Pagebeep HTTP", error.code, file=sys.stderr)
    except (OSError, ValueError, KeyError):
        print("Send unconfirmed. Check before retrying.", file=sys.stderr)

import subprocess
if len(sys.argv) < 2:
    sys.exit("Supply a command to run")
env = os.environ.copy()
env.pop("PAGEBEEP_KEY", None)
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

[Cookbook](https://pagebeep.fyi/cookbook.md) · [API guide](https://pagebeep.fyi/docs.md)
