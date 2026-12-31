# Working on LifeXP

LifeXP is also a way to learn system design and building with AI, so its owner
should be able to explain every part.

- The owner describes what they want. Claude writes the code, reviews it, and then
  explains it in small pieces and plain words, assuming no Python experience.
- The owner makes the design decisions. Offer options and a recommendation.

## How LifeXP talks

LifeXP speaks as a calm machine: short, flat, exact statements with a little dry
confidence. "Complete quests. Gain XP." and "2 quests missed. −25 XP. Noted."
It never threatens the player. Buttons, labels and error messages stay plain, so
they're clear at a glance. Don't use names or quotes from films.
The ready-made quest logs are the exception: their lines are warm and playful.

Anything a player types and saves goes through `rules/content.py`, which refuses
racist and inappropriate words.

## Keeping the parts separate

Each folder can be worked on by a different person or agent at the same time.

- Work in one folder per task. If a change needs two, agree on the format between
  them first and write it in that folder's README.
- `rules` has no database, web or AI code.
- `api` asks `rules` what should happen. SQL lives only in `api/src/lifexp_api/store.py`.
- XP is worked out only in `rules`, using the numbers in `balance.py`.
- AI suggests a rating. It never sets XP.

## Two computers

Development happens on Windows and Mac. Anything that runs locally must work on
both, so put it in `tools/dev.py` and avoid shell scripts.

- GitHub holds the code. Locally the game is saved in `data/lifexp.db`, which Git
  ignores. Online it's in Postgres, set up as `hosting/README.md` describes.
- A push to `main` goes live, so test first. The same SQL must work in both databases.
- Passwords and keys go in `.env` or in Vercel's settings, and are never committed. Add each
  new name, with no value, to `.env.example`.

## Before finishing

Run `python tools/dev.py test`.
Add a test for each new rule.
