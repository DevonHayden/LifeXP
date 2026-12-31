# API

The Python server. It saves the game and asks `rules` what should happen.

| Call | What it does |
|---|---|
| `GET /api/choices` | Default activities, ready-made quest logs, and what each rating is worth |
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

Every `POST` answers with the whole updated game: the quests, each with its streak
if it repeats, the player, the shop, the badges and the latest history. Sending a result twice counts
once. A change the rules refuse returns 409, with the reason in `detail`.

There are no accounts yet, so the server only listens on the computer it runs on.
