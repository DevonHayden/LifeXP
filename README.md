# LifeXP

Real life as a game. Classes, shifts and everyday tasks become quests that earn
XP, and missing one costs XP. LifeXP is a working name.

## Get it running in the browser

GitHub Codespaces gives you a ready-made computer in the browser, so there's
nothing to install.

1. On the repository page, choose **Code**, then **Codespaces**, then **Create
   codespace on main**. The first start takes a few minutes, because it runs the
   setup for you.
2. In the terminal at the bottom, type `python tools/dev.py test` and press Enter.
3. Type `python tools/dev.py start` and press Enter. LifeXP opens in a new tab.

Stop the codespace when you finish, so it doesn't use up your free hours.

## Get it running on your own computer

You need [Python](https://www.python.org/downloads/) 3.12 or later,
[Node.js](https://nodejs.org) 22 or later and [Git](https://git-scm.com). Run
these from the project folder. On a Mac, type `python3` in place of `python`.

```
python tools/dev.py setup
python tools/dev.py test
python tools/dev.py start
```

Setup is needed once on each computer, and again when the installed packages
change. `start` opens the app in your browser. Press Ctrl+C to stop it.

## Switching computers

1. Before you leave one computer, commit and push your work.
2. On the other computer, pull before you change anything.

Files that Git ignores, such as `.env`, don't travel with the code. Each computer
needs its own copy.

## The parts

| Folder | What it does | Status |
|---|---|---|
| `rules` | XP, levels, ratings and deadlines | First draft, with tests |
| `web` | The screens | First screen, on sample quests |
| `schedule_reader` | Turns a schedule into draft quests with AI | Not started |
| `hosting` | The API, database and hourly check on AWS | Not started |

`rules/practice` holds a small exercise. Run it with
`python tools/dev.py practice`.
