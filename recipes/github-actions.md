# How do I send GitHub Actions test results to my browser?

Public beta · Hosted sending requires a Pagebeep account. Keep PAGEBEEP_SEND unset for a dry run.

Preview recipe · The full trigger still needs end-to-end verification.

GitHub Actions runs your existing tests. A final Bash step posts the job result after success or failure. Cancelled jobs are skipped.

Example notification: Tests passed.

## Prompt

Dry run only. Do not enable live sending. Append a notification step to my GitHub Actions test job. Send pass or fail without logs, skip cancellations and keep the original job outcome. Follow https://pagebeep.fyi/cookbook/github-actions.md. Never print credentials or retry uncertain sends.

## Setup

For live alerts in the beta, connect a browser, allow notifications and create a source. Set PAGEBEEP_KEY in your secret manager and PAGEBEEP_SEND=yes only for the trusted workflow. Unset PAGEBEEP_SEND to disable alerts. Never share the key.

Append this list item under steps in a trusted Linux test job. Run once with passing tests and once with a failing test. After launch add PAGEBEEP_KEY as an Actions secret and set the repository variable PAGEBEEP_SEND to yes.

## Example

```yaml
- name: Send the test result
  if: ${{ success() || failure() }}
  continue-on-error: true
  shell: bash
  env:
    RESULT: ${{ job.status }}
    PAGEBEEP_KEY: ${{ secrets.PAGEBEEP_KEY }}
    PAGEBEEP_SEND: ${{ vars.PAGEBEEP_SEND }}
  run: |
    case "$RESULT" in
      success) message="Tests passed." ;;
      failure) message="Test job failed." ;;
      *) exit 0 ;;
    esac
    if [ "$PAGEBEEP_SEND" != yes ]; then
      echo "Dry run: $message"
      exit 0
    fi
    : "${PAGEBEEP_KEY:?Configure the Actions secret}"
    printf 'Authorization: Bearer %s\n' "$PAGEBEEP_KEY" |
      curl -q -sS --fail --max-time 10 -H @- \
        --data-raw "$message" https://api.pagebeep.fyi/v2/beeps
```

## Troubleshooting

Forked pull requests may lack secrets. Keep secrets away from untrusted code. Each matrix job runs its own step, so use one summary job if you want one Beep. HTTP 401 means check the source key. For 409, connect a device. Provider acceptance does not confirm receipt.

[Cookbook](https://pagebeep.fyi/cookbook.md) · [API guide](https://pagebeep.fyi/docs.md)
