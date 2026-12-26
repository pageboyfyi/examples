# Pagebeep examples

Send a browser notification when a command finishes or an automation needs attention. Try the examples locally without an account. Hosted sending is in **public beta**.

[Create an account](https://app.pagebeep.fyi/signup) · [API guide](https://pagebeep.fyi/docs) · [Agent skill](https://github.com/pagebeep/skills)

## Wait for an approval

This repository includes a dependency-free Python 3 wrapper. Create a dedicated interactive API source and provide PAGEBEEP_KEY privately. Unlike the one-way examples, the ask command sends immediately.

```sh
./pagebeep ask "Deploy build 42?" --allow --deny --expires-in 300
```

Only an explicit Allow returns exit status 0. On timeout, cancellation, denial or communication failure, stop the job. The same script supports the [Claude Code permission hook](recipes/claude-approval.md).

## Preview a notification

With Git, curl and Python 3 installed, run either example from this checkout.

```sh
git clone https://github.com/pagebeep/examples.git
cd examples
sh page.sh
python3 page.py
```

Both print `Dry run. Would send: Job finished.` without reading a key or making a network request.

## Send one live Beep

1. In [Settings](https://app.pagebeep.fyi/settings), enable browser notifications and confirm the connection.
2. In [Sources](https://app.pagebeep.fyi/sources), create an API key for the job. Inject it as `PAGEBEEP_KEY` through a secret manager.
3. Choose one command. It sends a Beep to every connected device on your account.

```sh
sh page.sh --send
# Or use the Python standard library
python3 page.py --send
```

For example, run `python3 -m unittest && sh page.sh --send` to beep only on success. To stop, remove the send step. Revoke the source to disable the key.

## GitHub Actions

Copy [the manual workflow](.github/workflows/pagebeep.yml) and both scripts into a trusted repository with the same paths. Run **Pagebeep example** from Actions with Send unchecked. For a live test, add the repository Actions secret `PAGEBEEP_KEY` and check Send on a trusted branch. Disable the workflow to stop it.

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

[API responses](https://pagebeep.fyi/docs) · [MIT license](LICENSE)

Pagebeep is made by [Four Boston](https://fourboston.com).

## Schedule a reminder

[Schedule a weekly report reminder](recipes/reminders.md) using a source key and curl. It runs on Pagebeep even when your computer is offline. Use a separate source per integration. A reminder belongs to the source that created it.
