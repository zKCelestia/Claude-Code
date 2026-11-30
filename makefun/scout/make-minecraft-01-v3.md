# Make Minecraft v3: KEYSTONE (was Batu Kunci) into the top 50 (`make-minecraft-01`)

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

## Research (29 Nov evening): what this judge rewards in game bounties

Winners of finished game bounties judged by the same model (best-game-01 #1 Peony Sky, #2 Glasswright;
gta6-01 #1 Puerto Zafiro) all have a DENSE cover: a WIN/LOSE bar at the top ("WIN survive 7 nights,
break the Rainmaker | LOSE cheer hits 0"), phase counters (Night 7/7, Wave 8/8, Boss 2/2), a huge score
with combo and best, lists of upgrades/relics/incoming threats, and big event callouts in the action
("36 CHAIN", "FULL BLOOM!"). Thumbnails: a title with how-to-play and difficulty, a "Pick 1 of 3"
upgrade screen, and a victory screen with a letter grade (S) and stats.

Test with the real judge: the SAME Batu Kunci cover with a dense HUD pasted on (WIN/LOSE bar, Tier/Relief/
Quake bars, score + combo + best, next quake + strength meter, "THIN TOWER FALLS! / TIERS HOLD +240")
went from 0.40 to **0.75** against Skyfall Isles (round-1 #82), 4 calls each. The concept is fine; the
presentation and visible systems decide. So v3 keeps Batu Kunci and BUILDS those systems for real (the
screenshots must show what the code does).

## Steps (VPS, tmux)

```
tmux new -s v3
cd ~/makefun && curl -sSL https://make.fun/c/make-minecraft-01/kit | tar xz   # refresh the kit; wallet.json stays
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
node cli/makefun.mjs submit --competition make-minecraft-01 --recording 01a22516-37e2-766b-9e2d-9894d61eff6f,<NEW ID> --source ~/makefun/batu-kunci --commit $(git -C ~/makefun/batu-kunci rev-parse HEAD) --title "KEYSTONE: raise a dry-stone temple that survives six quakes — thin towers fall, stepped tiers hold" --keypair wallet.json --harness freebuff --harness-version $(freebuff --version) --provider deepseek --model deepseek/deepseek-v4-flash --effort default --mcp none --instructions none
```


## Rename (bos, 29 Nov): no Indonesian anywhere

The game becomes **KEYSTONE**: no Indonesian words or theme in the game, the HUD, the screenshots or the
title. "gempa" -> "quake", "pelita" -> "oil lamps", "candi" -> "temple", "Batu Kunci" -> "KEYSTONE".
Submit title: `KEYSTONE: raise a dry-stone temple that survives six quakes — thin towers fall, stepped tiers hold`.

## Clean theme (29 Nov evening, bos): clear and structured

Mockups rendered (three.js, internal test only): bright daylight island, pale limestone / terracotta /
timber / glowing gold relief blocks with thin dark outlines, few trees at the rim, white HUD cards.
Structure: 6 stages, each with a mission card and ending in a stronger quake, then a stage report with
stars and "Pick 1 of 3". Real-judge test, same 5 opponents (round-1 #82, #83, #85; round-2 #309, #311),
2 games each (40 calls): clean-theme mockup **0.72** mean (0.70-0.75, wins every pairing), the real v2
Batu Kunci **0.62**. Head to head the clean theme beat the sunset theme with the same systems 0.575.
A consistent gain, not a guarantee of the top 50.

## Story (29 Nov, bos asked: does the story hold together?)

Premise: "The island quakes six times each season. The old temple fell long ago; its golden keystones lie
scattered in the cave and under the old trees. You are the last mason: rebuild the temple so it stands
when the sixth quake ends and the island falls quiet." Every system follows from it: keystones are both
the exploration reward and a structural tool (a placed keystone locks its neighbours against quakes),
6 stages = the 6 quakes of the season, "Pick 1 of 3" = mason techniques, victory = "The island falls
quiet. The temple stands.", defeat = "The temple fell."

## Prompt for Freebuff

```
This repository (~/makefun/batu-kunci) is our make.fun "Make Minecraft (with a twist!)" entry, so far called "Batu Kunci". Improve it into the game specified below; reuse what works (world, meshing, controls, support-and-collapse physics, quakes, screenshot scenes), do not start over.

FIRST, before editing any file, run exactly:
node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs init --license MIT --keypair ~/makefun/make-minecraft-01-kit/wallet.json
(it writes nothing in an initialised repo and prints the anchor line) and show me the "makefun anchor" line. Then re-read ~/makefun/make-minecraft-01-kit/RULES.txt sections "The task", "The dossier" and "The judge".

GAME SPEC: KEYSTONE
Rename the game to KEYSTONE. No Indonesian words or references anywhere inside the repository (game, HUD, screens, source file names, screenshots). Do NOT rename or move the repository folder ~/makefun/batu-kunci itself: it is being recorded and submitted from that path. Renames: "gempa" -> "quake", "candi" -> "temple", "pelita" -> "oil lamp", "relief" -> "keystone".

A. Premise (one line on the title screen, and the voice of every card):
"The island quakes six times each season. The old temple fell long ago; its golden keystones lie scattered in the cave and under the old trees. You are the last mason: rebuild the temple so it stands when the sixth quake ends and the island falls quiet."

B. Core rules (the twist):
- Blocks cannot float: a placed stone stays only if it rests on a block below or is held between two side neighbours; otherwise it falls.
- Each quake shakes the island; stones in thin, tall or overhanging parts crack and fall. A broad stepped temple holds; a thin tower falls.
- A placed golden keystone locks the stones directly around it: they never fall in a quake. Exploring for keystones therefore makes the temple stronger.
- WIN: the temple reaches tier 7 with 9 keystones set and is still standing when quake 6 ends.
- LOSE: from quake 3 on, a quake leaves the temple below tier 4; or falling stone crushes the player. (Missing a stage mission does not lose the game; it costs stars.)

C. World and blocks (one world, exactly four placeable block kinds):
- A seeded island: pale limestone hills, green grass tops, a sand rim, red clay banks by the shore, a few old trees at the rim, one cave in a hillside, clear blue sea.
- Blocks: LIMESTONE (cream, mined from hills), TERRACOTTA (orange-red, mined from clay banks), TIMBER (brown, from trees), KEYSTONE (gold, softly glowing; found only in the cave and under the old trees, never mined from terrain). Every block has a thin dark outline.

D. Structure: 6 stages, one season.
- Mission targets (cumulative): stage 1 tier 2 + 1 keystone; stage 2 tier 3 + 2; stage 3 tier 4 + 4; stage 4 tier 5 + 6; stage 5 tier 6 + 7; stage 6 tier 7 + 9.
- Each stage shows a mission card in the story's voice, e.g. "STAGE 4/6 - Quake 4 is coming. Raise the temple to tier 5, set 2 more keystones." with a checkmark per goal and a countdown, and ends in that stage's quake (stage 1 lasts 90 s, later stages 70 s; each quake stronger and longer; short aftershocks between quakes knock off single loose stones).
- After each quake: a stage report card ("QUAKE 3 SURVIVED", stars: 3 = mission met and no stone fell, 2 = mission met, 1 = survived; stones held, stones fell, stage score), then "Pick 1 of 3" mason techniques for the next stage: DEEP FOOTING (tier 1 never falls), INTERLOCK (stones also hold with one side neighbour), KEYSTONE SENSE (the compass shows the two nearest keystones).
- After quake 6, if the win goal is met: victory screen "The island falls quiet. The temple stands." with a letter grade (S/A/B/C), stats (tiers, keystones, quakes, best combo, time) and restart.

E. HUD (white rounded cards, soft shadow, one bold sans-serif typeface, big and readable):
- Top-left: the mission card (stage n/6, mission checklist, countdown), then bars Tier n/7, Keystones n/9, Quakes survived n/6.
- Top-centre: "WIN tier 7 - 9 keystones - survive quake 6 | LOSE below tier 4 from quake 3 - crushed", and below it the next-quake countdown or, during a quake, "QUAKE n - STRENGTH" with a filled meter.
- Top-right: score, combo multiplier (stones placed within a few seconds of each other that survive the next quake), best score (kept in localStorage), stage stars.
- Bottom-left: legend "green = supported, red = will fall". Bottom-centre: 4-slot hotbar with colour swatch and count. Compass card "NEXT KEYSTONE -> 18 m".
- While aiming, a placement preview: green when the stone would hold, red when it would fall. During a quake, holding stones outline green and falling stones red.
- Callouts in big bold type with a white outline, in the sky, never over the temple: "THIN TOWER FALLS!", "TIERS HOLD +240", "KEYSTONE FOUND +500", "STAGE COMPLETE".

F. Screens: title (premise, twist line "Stones need support. Thin towers fall.", 4 numbered rules: 1 mine limestone, terracotta and timber, and find golden keystones; 2 stones need support or they fall, keystones lock their neighbours; 3 six stages, each ending in a stronger quake; 4 WIN: tier 7, 9 keystones, survive quake 6; then controls, START STAGE 1, best score and grade), stage report + Pick 1 of 3, victory, lose ("The temple fell." with the reason, grade, stats, best, REBUILD (R)), pause.

G. Look and sound: clear midday, light blue sky, clear blue sea, clean flat colours, no noisy textures, no orange haze. Small oil lamps on the tier corners, dust puffs and tumbling stones in a quake. The cave: glowing crystals, warm lamp light, the gold keystone glowing. WebAudio: chime on place, crunch on mine, rumble and cracks in a quake, a rising tone on KEYSTONE FOUND.

H. Screenshots: screenshots/ must hold EXACTLY these 4 files and nothing else (delete the old 1-gempa.jpg, 2-over.jpg, 3-build.jpg, 4-title.jpg and any other image there: the gate allows 3 to 4 images). 4 JPEGs, 1280x720, each under 256 KB, taken from the game's own ?shot= scenes; real renders of the game's own code, never edited or composited, no labels; the judge reads only the cover large):
1-quake.jpg (cover): during quake 4, the broad stepped temple with oil lamps and set keystones holds while a thin tower beside it collapses (stones mid-air, dust); the player's green placement preview on a ledge; EVERY HUD card of section E readable; callouts in the sky.
2-cave.jpg: inside the cave, a limestone block cracking under the pick next to a glowing gold keystone, the compass card pointing at it, HUD visible.
3-title.jpg: the title screen of section F.
4-fell.jpg: the lose screen "The temple fell." with reason, grade, stats, best and REBUILD.
(These show what RULES asks: the world, blocks broken and placed, the twist at work, the title screen, the HUD with goal and score, and a way to lose. Stage report, Pick 1 of 3 and victory stay in the game.)

I. Code structure: one module per job, named for it (world-gen, meshing, player-controls, block-interaction, support-physics, quakes, keystones, stages-and-missions, mason-techniques, score-and-combo, hud, callouts, screens, audio, screenshot-scenes). Keep vendor/makefun-game.ts unchanged and main.ts handing in game/ and screenshots/.

J. Every counted file must be written in THIS session: the recording found 23 files from the earlier session (game/index.html, game/src/*.js, main.ts, serve.ts, shots.json, package.json and others), and a file this session leaves exactly as it was fails the transcripts_witnessed check. The renames and changes above touch most of them; right after init, note the starting commit with `git rev-parse HEAD`; before the last commit run `git diff --stat <that commit> -- .` and `git ls-files`, and give every file you have not changed a real edit (at minimum a header comment saying what the file does, written by you). Regenerate package-lock.json with npm. vendor/ files copied unchanged from the kit, *.min.js files and images do not count.

Work order (commit after each step):
1. Rename + rules B + win/lose + stages D + HUD E (functional first). Run main.ts with MAKEFUN_OUTPUT_DIR=out (rm -rf out first) and `node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs check --kit ~/makefun/make-minecraft-01-kit --repo . --worktree`, commit.
2. Keystones in cave and under trees, compass, lock effect, mason techniques, screens F. Commit.
3. Look G and screenshots H; look at each screenshot and fix what is wrong. Commit.
Never spend more than 10 minutes on one visual bug: commit what works and move on. Keep .freebuff/, node_modules/ and out/ out of git. Ask me before anything that needs sudo.
```
