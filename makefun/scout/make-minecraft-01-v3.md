# Make Minecraft v3: Batu Kunci into the top 50 (`make-minecraft-01`)

Closes **30 Nov 21:00 UTC (1 Dec 04:00 WIB)**. Round 3 cutoff **30 Nov 03:00 UTC (10:00 WIB)**: submit
v3 before it to get a rank before the final. 50 paid places ($1,000).

Built by bos in Freebuff on the VPS (Freebuff-only bounty). Liz directs, writes no code.

## Why v2 sits around #80 (real-judge mock, 29 Nov)

Against round-1 #82-85: lost 0.30 to Skyfall Isles, level 0.50 with Bloomdeep and Skyfall Quarry. The
judge's reasons for the others: a goal worth chasing written on the screen ("stand on the summit beacon
with 15 points to win"), a clear numbered loop on the title, a visible reason to explore (a lush cave
full of things), and progress you can read (Day 3, 23/40, blight 18 paces off). v2 shows none of them.

## Round 2 (29 Nov): Batu Kunci #314/723 (0.496)

Real-judge mock on the judged artifacts: Batu Kunci beats Rising Tide 0.70 (4 calls), beats
GROWSTONE (#311) 0.70, and both our games lose 0.30 to Skyfall Isles (round-1 #82). So keep Batu Kunci
as the final; the field simply got stronger. The judge sees the cover at 768x480 and the other three
as ~250 px thumbnails whose text it cannot read: **everything that wins (goal, progress, twist) must be
readable on the cover itself.** Skyfall Isles, which beats us, puts its numbered loop and win
condition in big text on its cover.

## Steps (VPS, tmux)

```
tmux new -s v3
cd ~/makefun/make-minecraft-01-kit
node cli/makefun.mjs record --competition make-minecraft-01 --source ~/makefun/batu-kunci
```
Wait for `recording <NEW ID> ... keep it running`. Then `ctrl b c`:
```
cd ~/makefun/batu-kunci
CODEBUFF_TRACE=1 freebuff
```
Paste the prompt below. When it is committed: `/exit`, then in another window
`node cli/makefun.mjs record --stop --competition make-minecraft-01`, send Liz the 4 screenshots
(SFTP `~/makefun/batu-kunci/screenshots/`) for the mock judge, and submit with BOTH recordings:
```
node cli/makefun.mjs submit --competition make-minecraft-01 --recording 01a22516-37e2-766b-9e2d-9894d61eff6f,<NEW ID> --source ~/makefun/batu-kunci --commit $(git -C ~/makefun/batu-kunci rev-parse HEAD) --title "Batu Kunci: raise a 7-tier dry-stone temple that survives six gempa" --keypair wallet.json --harness freebuff --harness-version $(freebuff --version) --provider deepseek --model deepseek/deepseek-v4-flash --effort default --mcp none --instructions none
```

## Prompt for Freebuff

```
This repository (~/makefun/batu-kunci) is our make.fun "Make Minecraft (with a twist!)" entry "Batu Kunci". Improve it; do not start over.

FIRST, before editing any file, run exactly:
node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs init --license MIT --keypair ~/makefun/make-minecraft-01-kit/wallet.json
(it writes nothing in an initialised repo and prints the anchor line) and show me the "makefun anchor" line.

Then read ~/makefun/make-minecraft-01-kit/RULES.txt section "The judge" again. The judge ranks: 1 fun (a world that generates, mining and building, a reason to explore, a challenge that builds, a score or goal worth chasing), 2 the twist, 3 polish, 4 complete. It sees mostly the 4 screenshots. Our entry loses on 1: the goal, the exploration and the progress are not visible. Fix exactly that:

1. A goal worth chasing: WIN by raising the temple to 7 tiers with 9 carved reliefs set and surviving the 6th gempa. Add a victory screen ("The temple stands") with the score breakdown and restart. Keep the existing lose rules.
2. Progress you can read: the HUD shows bars or counters "Tier 4/7", "Reliefs 5/9", "Gempa 3/6", the countdown to the next gempa, and the rising gempa strength. A short toast for each milestone.
3. A reason to explore: carved reliefs are only found in the cave and under the old banyan trees; they glow softly (emissive) and the HUD shows an arrow and distance to the nearest unfound relief. Make the cave worth seeing: glowing crystals, hanging roots, warm lantern light.
4. A challenge that builds: each gempa is stronger and longer; between them, short aftershock tremors knock off single loose stones.
5. Look: richer and more alive, still our own: frangipani and banyan trees, small oil lamps (pelita) on the temple tiers at dusk, incense smoke, dust and falling-stone particles in a gempa. Keep the warm sunset palette.
6. Title screen: the twist in one line, then 4 numbered rules (mine andesite and find reliefs; stones need support or they fall; a gempa every ~70 s, each stronger; WIN: 7 tiers, 9 reliefs, survive the 6th gempa), controls, start button.

Screenshots (4 JPEGs, 1280x720, each under 256 KB, cover first):
1-gempa.jpg (the cover, the only image the judge sees large): during a gempa, the broad stepped temple with pelita lamps holds while a thin tower beside it collapses (stones mid-air, dust). On the left, a large readable OBJECTIVE panel (an in-game HUD element, also shown in play): "WIN: 7 tiers - 9 reliefs - survive 6 gempa" with progress "Tier 5/7 - Reliefs 6/9 - Gempa 4/6" and a one-line rule "Stones need support. Thin towers fall." Big type (at least 22 px at 1280x720) so it reads at 768 px wide. Keep the screen uncluttered: no toast over the temple, small GEMPA banner at the top.
2-cave.jpg: inside the glowing cave, a carved relief stone glowing on the wall, the HUD arrow pointing at it.
3-title.jpg: the title screen with the 4 numbered rules and the win condition.
4-end.jpg: the victory screen "The temple stands" with the score breakdown and restart (the lose screen still exists in the game).

Work order: implement the goal, HUD progress and victory screen first, run main.ts with MAKEFUN_OUTPUT_DIR=out and `node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs check --kit ~/makefun/make-minecraft-01-kit --repo . --worktree`, git commit. Then the cave and relief hunt, commit. Then the look and the screenshots, commit after each step. Never spend more than 10 minutes on one visual bug. Keep .freebuff/, node_modules/ and out/ out of git. Ask me before anything that needs sudo.
```
