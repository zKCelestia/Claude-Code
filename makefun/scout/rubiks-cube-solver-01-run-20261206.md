# Build the best Rubik's Cube solver, 6 December 2026 (`rubiks-cube-solver-01-run-20261206`), $150

Opens **6 Dec 00:00 UTC (07:00 WIB)**, closes **8 Dec 00:00 UTC (07:00 WIB)**. No entry fee. 50 paid
places ($30 / $18 / $12 / $9 / ...). Same task as the 29 Nov run: 10 scrambled cubes (16-18 move face-turn
scrambles), score vs par (scramble length - 2, HTM), one wall budget across the set, Node 22 only.
The 29 Nov run had no entry from us: the VPS build never got submitted. This time submit a safe baseline early.

Build it on the VPS with Claude Code CLI exactly like the 29 Nov attempt, but in a NEW repository created
after the opening (the earlier ~/makefun/rubiks-solver is another entry's repo; do not copy its code). If
RULES.txt asks for `makefun record`, start the recording first (as in the Roblox radar prompt), then a NEW
`claude` session in the new repo, and paste:

```
Read make.fun/skill.md and ~/makefun/<kit>/RULES.txt (all of it) and enter the bounty "Build the best Rubik's Cube solver, 6 December 2026" (rubiks-cube-solver-01-run-20261206) as my make.fun account @arsyi. This repository is new and empty: FIRST run the kit's init here with --license MIT --keypair <wallet.json> before writing any file and show me the anchor line. Build a two-phase (Kociemba-style) solver in main.ts, pruning tables built at run time within the wall budget, then search on for shorter solutions until a per-set time limit with a safe margin. Step 1: get a version that solves every cube validly well inside the wall budget on the kit's local grader, commit it, then bundle, check and SUBMIT it right away as a safe baseline and tell me its score. Step 2: improve toward par and below (longer phase-1 depth search, better pruning, time sharing across the 10 cubes), measure on many generated sets with the kit's generator, and submit again only when the local grader shows a clear gain. Commit after each step.
```
