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

After a change to the packages, `test` and `start` run setup again for you. `start` opens the app in your browser. Press Ctrl+C to stop it.

## Switching computers

1. Before you leave one computer, commit and push your work.
2. On the other computer, pull before you change anything.

Files that Git ignores, such as `.env`, don't travel with the code. Each computer
needs its own copy.

## The parts

| Folder | What it does | Status |
|---|---|---|
| `rules` | XP, levels, deadlines, repeating quests, streaks and shop prices | Working, with tests |
| `api` | The server that saves quests and applies the rules | Working, with accounts |
| `web` | The screens | Sign-in, home page, shop and badges |
| `backgrounds` | Draws the backgrounds | One set of pictures, already in `web` |
| `avatars` | Draws the characters and shirts | One set of pictures, already in `web` |
| `schedule_reader` | Turns a schedule into draft quests with AI | Not started |
| `hosting` | The steps and setup for putting LifeXP online | Ready to deploy |

## How one tap travels

1. You choose **Done**. `web` sends the quest's id to `api`.
2. `api` opens the saved game and asks `rules` what should happen.
3. `rules` checks the deadline and works out the XP and coins.
4. `api` saves the result and answers with the updated game, and `web` shows it.

Repeating quests are created a week ahead, one for each day.

Your quests are saved in `data/lifexp.db` on the computer running LifeXP. Git
ignores that file. LifeXP online saves to its own database instead, so trying things
on your computer never touches your real game.
