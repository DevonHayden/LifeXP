# Working on LifeXP

LifeXP is also a way to learn system design and building with AI, so its owner
should be able to explain every part.

- Explain the idea and the trade-off before a change, in plain words.
- The owner makes the design decisions. Offer options and a recommendation.
- `rules/practice` is for the owner to write. Give hints, not the answer, unless asked.

## Keeping the parts separate

Each folder can be worked on by a different person or agent at the same time.

- Work in one folder per task. If a change needs two, agree on the format between
  them first and write it in that folder's README.
- `rules` has no database, web or AI code.
- XP is worked out only in `rules`, using the numbers in `balance.py`.
- AI suggests a rating. It never sets XP.

## Two computers

Development happens on Windows and Mac. Anything that runs locally must work on
both, so put it in `tools/dev.py` and avoid shell scripts.

- GitHub holds the code. An online database holds the data, from Phase 2.
- Passwords and keys go in `.env`, which is never committed. Add each new name,
  with no value, to `.env.example`.

## Before finishing

Run `python tools/dev.py test`.
Add a test for each new rule.
