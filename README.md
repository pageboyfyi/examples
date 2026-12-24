# Pageboy examples

Send a browser notification when a command finishes or an automation needs attention. Try the examples locally without an account. Hosted sending is in **private beta**.

[Join the waitlist](https://getpageboy.com/) · [API guide](https://pageboy.fyi/docs) · [Agent skill](https://github.com/pageboyfyi/skills)

## Preview a notification

With Git, curl and Python 3 installed, run either example from this checkout.

```sh
git clone https://github.com/pageboyfyi/examples.git
cd examples
sh page.sh
python3 page.py
```

Both print `Dry run. Would send: Job finished.` without reading a key or making a network request.

## Send one live page

1. In [Settings](https://pageboy.fyi/settings), enable browser notifications and confirm the connection.
2. In [Sources](https://pageboy.fyi/sources), create an API key for the job. Inject it as `PAGEBOY_KEY` through a secret manager.
3. Choose one command. It sends a page to every connected device on your account.

```sh
sh page.sh --send
# Or use the Python standard library
python3 page.py --send
```

For example, run `python3 -m unittest && sh page.sh --send` to page only on success. To stop, remove the send step. Revoke the source to disable the key.

## GitHub Actions

Copy [the manual workflow](.github/workflows/pageboy.yml) and both scripts into a trusted repository with the same paths. Run **Pageboy example** from Actions with Send unchecked. For a live test, add the repository Actions secret `PAGEBOY_KEY` and check Send on a trusted branch. Disable the workflow to stop it.

## Recipes

| Example | What triggers it |
| --- | --- |
| [Codex](recipes/codex.md) | A noninteractive agent process exits |
| [Claude Code](recipes/claude-code.md) | A tool requests permission |
| [Python backup](recipes/backup.md) | The backup fails |
| [GitHub Actions](recipes/github-actions.md) | A job passes or fails |
| [Restock watcher](recipes/restock.md) | A size changes from unavailable to available |

The recipes include their own dry-run instructions. Some run real tasks even with notifications disabled.

## Check the result

Provider acceptance does not confirm receipt. Partial means some devices failed. Never replay an uncertain send automatically. For 401 check the source key, for 409 connect a browser, and for 429 respect Retry-After before sending a new event. Keep secrets and private logs out of chat, commits and notifications.

[API responses](https://pageboy.fyi/docs) · [MIT license](LICENSE)

Pageboy is made by [Four Boston](https://fourboston.com).
