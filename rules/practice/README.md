# Your turn

Write `xp_until_next_level` in `rules/src/rules/levels.py`. It takes a player's
total XP and returns how much more they need to level up. The progress bar on the
main screen will use it.

**Example:** a player with 40 XP is at level 1. Level 2 needs 100 XP, so the
answer is 60.

You don't need any new math. `level_for` and `xp_to_reach`, in the same file,
already do the hard parts.

1. From the project folder, run `python tools/dev.py practice`. All five cases fail.
2. Before writing code, say in words how you'd work out the answer for 100 XP.
3. Replace the `raise` line with your version.
4. Run the tests again until all five pass.

If you're stuck, ask Claude Code for a hint and tell it not to give the answer.

When it passes, move the test into `tests/test_levels.py` so it always runs.
