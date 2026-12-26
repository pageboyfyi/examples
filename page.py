"""Notify once after a job completes."""
import argparse
import json
import os
import urllib.error
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def notify(message):
    key = os.environ.get("PAGEBEEP_KEY")
    if not key:
        raise SystemExit("Configure PAGEBEEP_KEY first")
    request = urllib.request.Request(
        "https://api.pagebeep.fyi/v1/pages",
        data=json.dumps({"message": message}).encode(),
        headers={
            "Authorization": "Bearer " + key,
            "User-Agent": "Pagebeep-Examples/1.0",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.build_opener(NoRedirect).open(request, timeout=15) as response:
            status = json.load(response)["status"]
    except urllib.error.HTTPError as error:
        raise SystemExit(f"Pagebeep HTTP {error.code}. Check configuration before sending again.")
    except (OSError, ValueError, KeyError):
        raise SystemExit("Unconfirmed. Do not retry automatically.")
    print(status)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()
    if args.send:
        notify("Job finished.")
    else:
        print("Dry run. Would send: Job finished.")
