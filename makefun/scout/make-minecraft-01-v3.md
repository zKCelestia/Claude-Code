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
This repository (~/makefun/batu-kunci) is our make.fun "Make Minecraft (with a twist!)" entry, so far called "Batu Kunci". Improve it; do not start over. Rename the game to KEYSTONE and remove every Indonesian word and reference from the game, HUD, title screen, files and screenshots: "gempa" becomes "quake", "candi" becomes "temple", "pelita" becomes "oil lamp". Keep the dry-stone temple and the earthquake twist.

FIRST, before editing any file, run exactly:
node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs init --license MIT --keypair ~/makefun/make-minecraft-01-kit/wallet.json
(it writes nothing in an initialised repo and prints the anchor line) and show me the "makefun anchor" line.

Then read ~/makefun/make-minecraft-01-kit/RULES.txt section "The judge" again. The judge ranks: 1 fun (a world that generates, mining and building, a reason to explore, a challenge that builds, a score or goal worth chasing), 2 the twist, 3 polish, 4 complete. It sees mostly the 4 screenshots. Our entry loses on 1: the goal, the exploration and the progress are not visible. Fix exactly that:

1. A goal worth chasing (shown on every mission card): WIN by raising the temple to 7 tiers with 9 carved keystones set and surviving the 6th quake. Add a victory screen ("The temple stands") with the score breakdown and restart. Keep the existing lose rules.
2. Progress you can read: the HUD shows bars or counters "Tier 4/7", "Keystones 5/9", "Quake 3/6", the countdown to the next quake, and the rising quake strength. A short toast for each milestone.
3. A reason to explore: carved keystones are only found in the cave and under the old banyan trees; they glow softly (emissive) and the HUD shows an arrow and distance to the nearest unfound keystone. Make the cave worth seeing: glowing crystals, hanging roots, warm lantern light.
4. A challenge that builds: each quake is stronger and longer; between them, short aftershock tremors knock off single loose stones.
5. Look: a CLEAN, BRIGHT, readable theme. Change the time of day to a clear midday: light blue sky, clear blue sea, a pale limestone island with green grass tops and a sand rim. Exactly four block kinds with very different colours and a thin dark outline on every block: pale limestone (cream), terracotta (orange-red), timber (brown) and the carved keystone (gold, softly glowing). Only a few simple trees, at the rim, so the temple is always the centre of the picture. During a quake every block that will hold gets a green outline and every block that will fall a red outline, so the twist reads at a glance. Small oil lamps on the tier corners, dust puffs and tumbling stones in a quake. No noisy textures, no dark or orange haze.
5b. Structure: the game is 6 stages. Each stage has a mission card (e.g. "STAGE 4/6 - raise the temple to tier 5, set 2 more keystones, survive quake 4" with checkmarks and a timer) and ends in that stage's quake, each stronger. After each quake: a stage report card ("QUAKE 3 SURVIVED", 1-3 stars, stones held, stones fell, stage score) and then the "Pick 1 of 3" blessing for the next stage. After quake 6: the victory screen with the letter grade.
5c. HUD style: white rounded cards with a soft shadow and one bold sans-serif typeface, big and readable: mission card top-left (mission checklist, then Tier / Keystones / Quakes bars), the WIN/LOSE bar and quake strength top-centre, score / combo / best / stars top-right, the green/red legend bottom-left, a 4-slot hotbar with colour swatch and count bottom-centre. Callouts in big bold type with a white outline, placed in the sky, never over the temple.
6. Story, one premise behind every system: "The island quakes six times each season. The old temple fell long ago; its golden keystones lie scattered in the cave and under the old trees. You are the last mason: rebuild the temple so it stands when the sixth quake ends and the island falls quiet." The carved relief stones already in the game ARE these golden keystones: rename them "keystones" everywhere (code, HUD, screens), and make each placed keystone lock the stones around it (its neighbours never fall in a quake), so exploring directly makes the temple stronger. Mission cards speak in the story ("Quake 4 is coming. Raise tier 5 and set 2 keystones."), the "Pick 1 of 3" choices are mason techniques learned after each quake (Deep Footing, Interlock, Keystone Sense), the victory screen says "The island falls quiet. The temple stands." and the lose screen "The temple fell."
6a. Title screen: the premise in one line, the twist in one line, then 4 numbered rules (mine andesite and find keystones; stones need support or they fall; a quake every ~70 s, each stronger; WIN: 7 tiers, 9 keystones, survive the 6th quake), controls, start button.

7. Real systems the HUD shows, implemented in the game (not painted on): a WIN/LOSE bar at the top of the screen ("WIN 7 tiers - 9 keystones - survive quake 6 | LOSE temple under 4 tiers - crushed"); a score with a combo multiplier (stones placed in quick succession that survive the next quake) and the best score kept in localStorage; a quake strength meter and countdown; big event callouts in the world ("THIN TOWER FALLS!", "TIERS HOLD +240", "KEYSTONE FOUND +500"); between quake a "Pick 1 of 3" blessing (e.g. Keystone: stones lock to one neighbour; Deep Footing: the first tier never falls; Relief Compass: the arrow shows two keystones) that changes the next build; a victory screen with a letter grade (S/A/B/C) and stats (tiers, keystones, quake, combo, time).

Screenshots (4 JPEGs, 1280x720, each under 256 KB, cover first; the judge reads only the cover large, so the cover must be DENSE and readable: every HUD panel above on screen, bright, big type):
1-quake.jpg (the cover, the only image the judge sees large): during a quake, the broad stepped temple with oil lamps holds while a thin tower beside it collapses (stones mid-air, dust), the player placing a stone with the green/red support preview, and EVERY HUD panel readable in big type: the WIN/LOSE bar, Tier/Relief/Quake progress, score with combo and best, quake strength and countdown, a callout ("THIN TOWER FALLS!" / "TIERS HOLD +240").
2-cave.jpg: inside the glowing cave, mining (a cracking block) next to a carved keystone stone glowing on the wall, the HUD arrow pointing at it.
3-title.jpg: the title screen with the twist in one line, the 4 numbered rules, the win condition and controls.
4-fell.jpg: the lose screen "The temple fell" with the letter grade, stats, best score and restart.
(RULES, The dossier: screenshots should show the world, blocks broken and placed, the twist at work, the title screen, the HUD with its goal or score, and a way to lose. The "Pick 1 of 3" and victory screens stay in the game, not in the screenshots. Every screenshot is a real render of the game's own code, never edited or composited.)

Code structure (the judge's outline shows file and function names): put each new system in its own module named for its job (goal-and-victory, hud-progress, combo-score, quake-strength, blessings, keystone-compass, callouts), and keep one world and the four block kinds.

Work order: implement the goal, HUD progress and victory screen first, run main.ts with MAKEFUN_OUTPUT_DIR=out and `node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs check --kit ~/makefun/make-minecraft-01-kit --repo . --worktree`, git commit. Then the cave and keystone hunt, commit. Then the look and the screenshots, commit after each step. Never spend more than 10 minutes on one visual bug. Keep .freebuff/, node_modules/ and out/ out of git. Ask me before anything that needs sudo.
```
