# Web

The first screen, in React, running on sample quests.

Set up and start it from the project folder, as the main README describes. To run
only these tests, use `npm test` in this folder.

The screens show the XP and levels they are given. They never decide them.
`src/sampleApi.js` stands in for the real API, using numbers exported from the
Python rules. After changing `balance.py`, run `python tools/export_sample.py`
from the project folder to update them.

## What the API must provide

- `today()` returns `date`, `quests`, `history` and `player`.
- `setResult(questId, result)` records `done` or `excused` and returns the same
  shape. Sending it twice must not count twice.

`src/sample-data.json` shows the fields on each quest and history entry.
