# KEYSTONE v4 polish (`make-minecraft-01`), final 1 Dec 04:00 WIB

Round 3: KEYSTONE #46/871 (0.659). Real-judge vs #41-45: 0.60, 0.575, 0.30 (MOSSLIGHT), 0.30
(CORELIGHT), 0.40 (POLDER); the losses cite polish / art direction and a Minecraft-like flat green
field. Mockup of the new cover (warm Mediterranean limestone, close framing, feats card) took MOSSLIGHT
0.30 -> 0.60; mean vs four 0.40 -> 0.475. Submit v4 only if it beats the current KEYSTONE
(submission:01a22a54-c819-712b-88f6-1f4045ff97ec) clearly in the real-judge mock.

Steps (VPS):
```
tmux new -s v4
cd ~/makefun/make-minecraft-01-kit
node cli/makefun.mjs record --stop --competition make-minecraft-01     # stops a stray recording if any
node cli/makefun.mjs record --competition make-minecraft-01 --source ~/makefun/batu-kunci
```
new window (ctrl b c): `cd ~/makefun/batu-kunci && CODEBUFF_TRACE=1 freebuff`, paste the prompt.
Submit with all three recordings: 01a22516-37e2-766b-9e2d-9894d61eff6f,01a229e6-d469-71b5-924e-b08871770ed5,<v4 ID>.

## Prompt for Freebuff

```
This repository (~/makefun/batu-kunci) is our make.fun "Make Minecraft (with a twist!)" entry KEYSTONE, already working and committed. This session is ONE focused polish pass; keep every rule, system and screen that exists. Do not rename or move the folder.

FIRST, before editing any file, run exactly:
node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs init --license MIT --keypair ~/makefun/make-minecraft-01-kit/wallet.json
and show me the "makefun anchor" line. Then note the starting commit with `git rev-parse HEAD`.

Why: the judge ranks entries just above ours higher for polish and a distinctive art direction; ours reads as a flat green field of grass-topped blocks that looks like Minecraft, with a small temple. Change exactly this:

1. Art direction, warm Mediterranean island at golden hour: replace every green grass-topped block with whitewashed limestone terraces (warm white #f7f1e3, sides #e8dcc4) with scattered olive-moss patches (#a9b06a); no block may look like a Minecraft grass block (no green top over brown dirt sides). Sea turquoise (#2bb5c4), sky a soft gradient from light blue at the top to warm peach at the horizon, a low warm sun (#ffe2b0) with long soft shadows, light distance fog. Trees: olive trees with grey-green leaves. Keep terracotta, timber and the glowing gold keystones; keep thin dark block outlines.
2. Cover framing (screenshot 1-quake.jpg): camera much closer and a bit lower so the stepped temple fills about 45% of the frame, the collapsing thin tower beside it on the right, no empty foreground. All HUD cards stay readable.
3. Depth you can see: FEATS, 12 real achievements tracked and saved in localStorage (First keystone; Keystone from the cave; 3 keystones from under the trees; Tier 3 before quake 2; Tier 5 before quake 4; Combo x3; No stone lost in a quake; All 9 keystones; Survive quake 6; Grade S; Win on RELENTLESS; Use all four block kinds in one tier), shown as a "FEATS n/12" card in the HUD under the score (latest 3 ticked, next one open), on the stage report, and on the title. MODES on the title: CALM (weaker quakes), STEADFAST (as now), RELENTLESS (stronger, shorter stages), each with its own best score.
4. Every file that existed at the starting commit must get a real edit in this session (at least one new comment line saying what changed in it); vendor/ files from the kit, *.min.js, LICENSE and images excepted.

Keep: no Indonesian words anywhere; one world, four block kinds; screenshots/ holds EXACTLY 1-quake.jpg, 2-cave.jpg, 3-title.jpg, 4-fell.jpg (1280x720 JPEG, each under 256 KB, real renders of ?shot= scenes, no labels).

Work order, commit after each step:
1. Art direction (1) and cover framing (2). rm -rf out; MAKEFUN_OUTPUT_DIR=out node main.ts; `node ~/makefun/make-minecraft-01-kit/cli/makefun.mjs check --kit ~/makefun/make-minecraft-01-kit --repo . --worktree`; commit.
2. Screenshots: start `node serve.ts --port 8123` and `node scripts/shoot.mjs > /tmp/shots.log 2>&1` as BACKGROUND processes, poll the log, look at all 4 images, commit.
3. Feats and modes (3), then step 4, re-take screenshots the same way, run the check, commit.
This session has a time limit of about one hour: commit early, never spend more than 10 minutes on one visual bug.
```
