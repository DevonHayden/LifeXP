# API

The Python server. It saves the game and asks `rules` what should happen.

| Call | What it does |
|---|---|
| `GET /api/choices` | Default activities, ready-made quest logs, and what each rating is worth |
| `POST /api/account` | Creates a player from a `username` and `password`, and signs in |
| `POST /api/session` | Signs in with a `username` and `password` |
| `POST /api/session/end` | Signs out |
| `POST /api/open` | Saves the time zone and marks overdue quests as missed |
| `POST /api/username` | Saves the player's `username` |
| `POST /api/introduction/finish` | Remembers that the introduction is finished |
| `POST /api/quests` | Adds a quest: `name`, `rating`, `date`, `start_time` or `null`, and `repeat_days` such as `["mon", "thu"]`, empty for one time. `titles` is how many blanks it has to fill in |
| `POST /api/quests/many` | Adds a list of `quests` at once, all of them or none |
| `POST /api/quests/{id}/titles` | Fills in the `titles` of a quest that has room for some |
| `POST /api/quests/{id}/result` | `result` is `done` or `cancelled` |
| `POST /api/quests/{id}/undo` | Takes the result back, until the deadline |
| `POST /api/quests/{id}/move` | Gives an open quest a new `date` |
| `POST /api/plans/{id}/stop` | Stops a quest repeating after today |
| `POST /api/shop/{item}/buy` | Spends coins on an item and starts using it |
| `POST /api/items/payday/use` | Doubles the XP of quests finished in the next 24 hours |
| `POST /api/shop/{item}/use` | Switches to an item the player owns |

Every other `POST` answers with the whole updated game: the quests, each with its streak
if it repeats, the player, the shop, the badges and the latest history. Sending a result twice counts
once. A change the rules refuse returns 409, with the reason in `detail`.

## Signing in

- Passwords are saved scrambled with scrypt, which can't be reversed and is slow to
  guess. Ten wrong tries pause that username for 15 minutes.
- Signing in gives the browser a long random token in a cookie that code on the page
  can't read. The database keeps only its hash. Without it, a call returns 401.
- Every query in `store.py` includes the player's id, so players only reach their
  own game.

## Where it saves

On your computer it's SQLite, in `data/lifexp.db`. Online it's Postgres, at the
address in `DATABASE_URL`. Both run the same steps and SQL from `store.py`. The first
account created on your computer takes over the game you already had there.

To run the tests on Postgres too, set `TEST_DATABASE_URL` to an empty database. The
tests erase it. GitHub does this on every push.
