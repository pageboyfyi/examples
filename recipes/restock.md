# How can I get a restock alert for my size?

Public beta · Hosted sending requires a Pagebeep account. Keep PAGEBEEP_SEND unset for a dry run.

Your scheduler runs Python against a permitted inventory feed. It remembers the last availability and sends only on a change from unavailable to available.

Example notification: Green jacket, size M, back in stock.

## Prompt

Dry run only. Do not enable live sending. Use a permitted product feed to watch the green jacket in size M. Establish a baseline, beep me only on restock and wait for another sellout before alerting again. Follow https://pagebeep.fyi/cookbook/restock.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBEEP_KEY in your secret manager and PAGEBEEP_SEND=yes only for the trusted workflow. Unset PAGEBEEP_SEND to disable alerts. Never share the key.

Save as restock.py. Have your feed adapter write a local stock.json containing {"M": false} for this jacket. Run python3 restock.py, change false to true and run twice more. Only the second run should alert. Schedule non-overlapping checks at the supplier’s allowed interval.

## Example

```python
import json, os, sys, urllib.request, urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def beep(message):
    if os.getenv("PAGEBEEP_SEND") != "yes":
        print("Dry run:", message, file=sys.stderr)
        return
    key = os.getenv("PAGEBEEP_KEY")
    if not key:
        print("Missing PAGEBEEP_KEY", file=sys.stderr)
        return
    try:
        request = urllib.request.Request(
            "https://api.pagebeep.fyi/v2/beeps",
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

from pathlib import Path
folder = Path(__file__).resolve().parent
state = folder / ".green-jacket-M.json"
available = json.loads((folder / "stock.json").read_text())["M"]
if type(available) is not bool:
    sys.exit("Expected a boolean for size M")
before = json.loads(state.read_text()) if state.exists() else None
# Save first so an uncertain send is never automatically repeated.
state.write_text(json.dumps(available))
if before is False and available:
    beep("Green jacket, size M, back in stock.")
```

## Troubleshooting

Use a separate state file per product and size. The first check is silent. Reset the baseline after testing. A failed send consumes that transition. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pagebeep.fyi/cookbook.md) · [API guide](https://pagebeep.fyi/docs.md)
