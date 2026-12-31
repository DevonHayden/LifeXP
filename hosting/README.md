# Hosting

LifeXP runs on two free plans. Vercel serves the screens and the Python server
from one address, and Neon holds the Postgres database. Neither needs a card.

## Going live the first time

1. Open <https://vercel.com/new> and sign in with GitHub. Find **LifeXP** and
   choose **Import**. If it isn't listed, choose **Adjust GitHub App Permissions**
   and allow the LifeXP repository.
2. Leave every setting as it is and choose **Deploy**. The page will open, but
   nothing can be saved yet.
3. In the project, open **Storage**, choose **Neon**, and create a database on the
   **Free** plan. Pick the **Washington, D.C.** region, next to the server, and
   turn **Auth** off, because LifeXP has its own sign-in.
4. Connect the database to the LifeXP project. Vercel then keeps its address in
   `DATABASE_URL`, so you never copy a password.
5. Open **Deployments**, choose the **⋯** menu on the newest one, and choose
   **Redeploy**, so the server can see the database.

Open the short address under **Domains**, such as `lifexp-ivory.vercel.app`. If
Vercel says the deployment can't be found, add that address there again, connected
to **Production**. The long addresses each belong to one version and never update.

The first visit creates the tables. After that, every push to `main` goes live by
itself in about a minute.

## How it fits together

- `vercel.json` in the main folder sends `/api` to the server and everything else
  to the screens. `requirements.txt` lists what the server needs.
- `server.py` only tells Vercel where the server is.
- There's no hourly check. `api` marks missed quests when a player opens the app.
- The database allows one ledger entry per `key` for each player, so a repeated
  request is safe. XP changes for one player happen one at a time.

## Limits

- Neon's free plan holds 1 GB and keeps 6 hours of history. It sleeps after 5
  quiet minutes, so the first load after that is slower.
- Vercel's free plan is for personal projects, not for selling something.
- `api` accepts 100 players, so strangers can't fill the database. Change
  `MAX_PLAYERS` in `api/src/lifexp_api/store.py`.
- There's no "forgot password" yet, because LifeXP never asks for an email.
