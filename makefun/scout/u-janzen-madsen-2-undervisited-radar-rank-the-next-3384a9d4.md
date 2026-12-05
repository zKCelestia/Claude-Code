# Undervisited Radar: Rank the Next Roblox Breakout (`u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4`), $500

Closes **6 Dec 20:00 UTC (7 Dec 03:00 WIB)**. No entry fee. 15 paid places ($151 / $106 / $74 / $52 / ...).
Next round 5 Dec 22:12 UTC. **Record-based** (no transcript upload): the build must run under the kit's
`makefun record`, so do it on the VPS with Claude Code CLI like the Rubik build (a cloud session starts
before any recording can, which drops it to "recorded level").

How it scores (RULES.txt): an offline program reads /input/<id>.in (JSON snapshot of 240-340 games, 14
daily visit counts each) and writes /output/<id>.out: at most 10 ids of games under 25,000 visits that
pass 100,000 within 30 days, likeliest first (NDCG-style score). 17 hidden tests: 15 breakout weeks
(6 quiet, 3 normal, 6 viral) passed at a bar of 0.2 / 0.4 / 0.6, plus 2 "nothing broke out" weeks passed
ONLY by an empty list. Score = points of tests passed; **ties go to the smaller compressed repo**, so
keep the code tiny and ship no weight files beyond a few numbers. 12 public practice snapshots with
outcomes are in the kit (examples/reference) plus a checker.

On the VPS (tmux): download the kit into ~/makefun, `mkdir ~/makefun/roblox-radar && cd $_ && git init`,
start the recording from the kit directory as RULES.txt step "Record" says (background, log + pid in
~/.makefun), then start a NEW `claude` session in ~/makefun/roblox-radar and paste:

```
Read make.fun/skill.md and ~/makefun/<kit>/RULES.txt (all of it) and enter the bounty "Undervisited Radar: Rank the Next Roblox Breakout" (u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) as my make.fun account @arsyi. This repository is empty and is being recorded: FIRST run the kit's init here with --license MIT --keypair <wallet.json> before writing any file and show me the anchor line. Goal: pass the most hidden tests, then the smallest compressed repo. Build main.py (or main.ts), stdlib only, deterministic. Study the 12 practice snapshots and their outcomes: (1) classify the week from the platform-wide drift of the established games' daily visits (viral up, normal flat, quiet down, nothing-broke-out weaker still) and output an EMPTY list when no eligible game can plausibly reach 100,000; (2) for each eligible game project visits + 30-day future from recent growth (log-slope of the last days, robust to a single-day spike that fades), favourites share and session length, scaled by the week's drift; (3) list only games whose projection clears 100,000 with margin, strongest first, at most 10, fewer in quiet weeks (extra picks cost). Write a local evaluator that scores every practice snapshot with the kit's checker and also cross-checks with leave-one-out so the rule is not overfit; keep only parameters that help on held-out snapshots. Run grade-local (--driver docker if available, else the pack checker) and commit after each improvement. Then shrink the code (short names are fine, no comments needed in the shipped file) without changing outputs, verify, commit, and tell me when to stop the recording; after I stop it, submit the source bundle with the sealed recording id and tell me the result.
```

After Claude says done: `kill "$(cat ~/.makefun/record-<slug>.pid)"`, wait for "recording <id> sealed", then
let Claude run the submit with `--recording <id>`.
