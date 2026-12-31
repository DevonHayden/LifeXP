# Hosting

Putting `api` on AWS Lambda with an hourly check, and moving to the Neon database.
Until the hourly check exists, `api` marks missed quests when the app is opened.

- The API uses `rules` for every XP change.
- The database must allow only one ledger entry per `key` for each player. That
  makes repeated requests safe, as `Ledger` does in memory.
- XP changes for one player must happen one at a time, because the size of a
  loss depends on the current total.
