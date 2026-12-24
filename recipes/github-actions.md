# How do I send GitHub Actions test results to my browser?

Private beta · Hosted sending requires an invitation. Keep PAGEBOY_SEND unset for a dry run.

Preview recipe · The full trigger still needs end-to-end verification.

GitHub Actions runs your existing tests. A final Bash step posts the job result after success or failure. Cancelled jobs are skipped.

Example notification: Tests passed.

## Prompt

Dry run only. Do not enable live sending. Append a notification step to my GitHub Actions test job. Send pass or fail without logs, skip cancellations and keep the original job outcome. Follow https://pageboy.fyi/cookbook/github-actions.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBOY_KEY in your secret manager and PAGEBOY_SEND=yes only for the trusted workflow. Unset PAGEBOY_SEND to disable alerts. Never share the key.

Append this list item under steps in a trusted Linux test job. Run once with passing tests and once with a failing test. After launch add PAGEBOY_KEY as an Actions secret and set the repository variable PAGEBOY_SEND to yes.

## Example

```yaml
- name: Page the test result
  if: ${{ success() || failure() }}
  continue-on-error: true
  shell: bash
  env:
    RESULT: ${{ job.status }}
    PAGEBOY_KEY: ${{ secrets.PAGEBOY_KEY }}
    PAGEBOY_SEND: ${{ vars.PAGEBOY_SEND }}
  run: |
    case "$RESULT" in
      success) message="Tests passed." ;;
      failure) message="Test job failed." ;;
      *) exit 0 ;;
    esac
    if [ "$PAGEBOY_SEND" != yes ]; then
      echo "Dry run: $message"
      exit 0
    fi
    : "${PAGEBOY_KEY:?Configure the Actions secret}"
    printf 'Authorization: Bearer %s\n' "$PAGEBOY_KEY" |
      curl -q -sS --fail --max-time 10 -H @- \
        --data-raw "$message" https://api.pageboy.fyi/v1/pages
```

## Troubleshooting

Forked pull requests may lack secrets. Keep secrets away from untrusted code. Each matrix job runs its own step, so use one summary job if you want one page. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pageboy.fyi/cookbook.md) · [API guide](https://pageboy.fyi/docs.md)
