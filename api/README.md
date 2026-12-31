# API

The Python server. It saves the game and asks `rules` what should happen.

| Call | What it does |
|---|---|
| `GET /api/choices` | Default activities, and what each rating is worth |
| `POST /api/open` | Saves the time zone and marks overdue quests as missed |
| `POST /api/quests` | Adds a quest: `name`, `rating`, `date`, `start_time` or `null` |
| `POST /api/quests/{id}/result` | `result` is `done` or `cancelled` |
| `POST /api/quests/{id}/undo` | Takes the result back, until the deadline |
| `POST /api/quests/{id}/move` | Gives an open quest a new `date` |

Every `POST` answers with the whole updated game. Sending a result twice counts
once. A change the rules refuse returns 409, with the reason in `detail`.

There are no accounts yet, so the server only listens on the computer it runs on.
