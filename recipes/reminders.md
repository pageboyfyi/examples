# Schedule a weekly reminder

Developer · About 5 min · Dev & Ops

Get a Beep every Friday at 4 PM in New York, even after your script exits.

Example notification: Submit the weekly report

## Setup

Sign in to Pagebeep and connect a device in Settings before testing delivery.

1. Connect a device. Create a Script or agent source and store the key as PAGEBEEP_KEY.

2. Choose the time zone, days and local time. Run this command once to create a real reminder. Save the returned id and check next_at in UTC.

3. Open My Sources to edit, pause or remove it. You can also use DELETE /v2/reminders/{id} with the same key.

[Set up in Pagebeep](https://app.pagebeep.fyi/sources/new#add-api)

[Read the guide](https://pagebeep.fyi/docs/api#reminders)

## Schedule the weekly Beep

```sh
curl -q -fsS https://api.pagebeep.fyi/v2/reminders \
  -H "Authorization: Bearer $PAGEBEEP_KEY" \
  -H "Content-Type: application/json" \
  --data '{
  "message": "Submit the weekly report",
  "timezone": "America/New_York",
  "repeat": "weekly",
  "days": [
    "friday"
  ],
  "time": "16:00",
  "idempotency_key": "weekly-report-1"
}'
```

## Prompt

Start with a dry run and ask before enabling sends. Prepare a Friday reminder for my weekly report at 4 PM in America/New_York. Show me the schedule and ask before creating it. Follow https://pagebeep.fyi/cookbook/reminders.md. Never print credentials or retry uncertain sends.

## Troubleshooting

Checks run about every five minutes. If the response is lost, retry with the same idempotency key within 24 hours. Use a fresh key for a different reminder.

[Cookbook](https://pagebeep.fyi/cookbook.md) · [API guide](https://pagebeep.fyi/docs.md)
