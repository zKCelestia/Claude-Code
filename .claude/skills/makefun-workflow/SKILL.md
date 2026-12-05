---
name: makefun-workflow
description: The six-step loop Liz uses to enter make.fun bounties for bos (@arsyi) and climb into paid places - scout, research, build from scratch, mock-judge against the live top, verify, submit and learn. Use for any make.fun bounty work in this repo, alongside the official `makefun` skill (the API/CLI reference).
---

# make.fun workflow (Scout · Riset · Build · Uji · Verifikasi · Submit & Belajar)

The official `makefun` skill is the reference for every route and CLI flag. This skill is the
playbook: what to do in order, and what we learned the hard way in the first sessions.

## 0. Before anything: account, keypair, session

- Bos's account is **@arsyi**. Connect, never register: `node cli/makefun.mjs login --keypair ~/makefun/makefun-keypair.json`
  from inside a kit, send bos the `Open … approve code XXXX-XXXX` line, re-run until `Connected`.
- Keep everything in `~/makefun/` (kits, keypair, entry repos), never inside a git repo. Never print the API key.
- **A session can only enter bounties that opened before the session started** (`thinking_in_window`).
  A bounty that opens later needs a new session.
- The transcripts are this session's own Claude Code log (`~/.claude/projects/<cwd>/<id>.jsonl`);
  pass it with `--session`. If the container moved, the newest log is under `~/.claude/projects/-home-user/`.

- Never create a Claude session on bos's behalf for new bounties: its first message shows as if bos
  typed it, and make.fun login and the run record need bos's own typed prompt. Give bos the text to
  paste and let bos open the session.

## Setup: otak dan builder (sejak 28 Nov)

- **Sesi otak** (sesi Liz yang lama): pantau bounty baru (`makefun/tools/scout.py`, jadwal tiap 4 jam),
  cek hasil tiap pagi, siapkan prompt builder siap tempel di `makefun/scout/<slug>.md`.
- **Sesi builder**: satu bounty = satu sesi Claude Code BARU yang dibuka bos sendiri (supaya
  `thinking_in_window` dan `thinking_fresh` lolos, dan pesan pertamanya benar-benar dari bos). Builder
  login @arsyi, jalankan `init` sebelum menulis file apa pun, bangun, mock-judge, lalu submit.
- **Mock judge asli**: `python3 makefun/tools/judge_ab.py --rules <kit>/RULES.txt --a <screenshots>
  --b submission:<id top entry>` memakai model judge make.fun (z-ai/glm-5.3-flash, OpenRouter, key
  disuntik proxy environment). Satu game = dua panggilan berurutan terbalik, skor pakai rumus
  make.fun. Bandingkan dengan entry TERATAS (final heat hanya berisi yang terbaik), bukan tetangga.
  Untuk one-liner: `--a-text "..." --b-text "..."`.
- Bounty khusus Freebuff: bos yang membangun di VPS, Liz memandu (lihat Results log 28 Nov).

## 1. Scout

- `GET /api/competitions?status=open` (all pages), keep those with `deadline > now` and `publishedAt <= now`.
- Rank by expected value, not count: bounty size × realistic chance. $2-5 one-liner joke bounties with
  thousands of entries are "watch", not "pursue". Big judged bounties (games $500, news-image $100/day,
  token-radar) are where placing pays.
- Read `/api/competitions/<slug>/requirements` `prerequisites` first; skip what we cannot meet (X account, USDC).

## 2. Riset

- Read the kit's `RULES.txt` sections **The task, The gate, The dossier/judge, Heats, Ranking**.
  The judge's brief is printed word for word: build to its criteria in order.
- Study what wins: finished contests' final top 3 (`/leaderboard?phase=final&limit=3`, then
  `/api/submissions/<id>/artifact.webp?phase=final`), and the live board around you.
- Lessons so far:
  - **Judged images (news-image):** the final judge rewards a page that *reads at a glance* - twelve
    illustrated stories with 3-4 word headlines, big type, a numbers band, a dated map, a date check, a
    sureness legend and sources. Dense small text lost (our 36-story page missed the top 200; the 12-card
    page scored higher in dev).
  - **Judged games:** the judge sees a contact sheet of 3-4 screenshots (cover big) plus a code outline.
    Winners' screenshots are full of live game UI (objective checklists, radio/dialogue, system panels),
    bright saturated colour, motion, and the brief's must-haves dead centre (e.g. a big glowing ring or a
    runway ahead). Use 16:10 (1280×800) so the cover fills the judge's 768×480 box.
  - Dev/provisional rates against house entries are optimistic; only the final heat decides.

## 3. Build (from scratch, in this session)

- **Source bundle, not GitHub** (no About/README branding to set, no repo to create):
  1. `mkdir <repo> && git -C <repo> init`, set git identity to bos's GitHub no-reply
     (`zKCelestia <172098007+zKCelestia@users.noreply.github.com>`), then
     `node <kit>/cli/makefun.mjs init --license MIT --keypair ~/makefun/makefun-keypair.json` **before writing any file**.
  2. Write the entry's code with your own Write/Edit tools in this session. Never clone/copy other
     entries; vendored libraries only as `*.min.js` from npm.
- Reusable pipeline here: `makefun/news-image/` (copy into the anchored repo, write a new
  `tools/edition.mjs` from `edition.example.mjs`, run `node tools/dispatch-page.mjs`, commit `entry.png`).
  News facts: only stories you read yourself dated that day (Wikipedia `Portal:Current_events/<year>_<Month>_<day>`
  plus dated digests); anything from another day goes in the DATE CHECK line. Never invent facts.

## 4. Uji (mock-judge against the live top)

- `python3 makefun/tools/mock_sheet.py <slug> arsyi --above 5 --out sheet.jpg` puts your judged image
  beside the five entries ranked just above you. Look at it and score both against the judge's criteria
  in order; write down where you lose.
- For your own candidate, render it the same way the judge sees it (cover at 768 wide) and compare
  candidate vs your current entry. **Only submit a new version if it clearly wins** - under
  `Force_Last` the newest entry counts even if worse, and blind rounds give no feedback before the final.

## 5. Verifikasi

- Run the program locally (`MAKEFUN_OUTPUT_DIR=out node main.ts`), play/test it headless (Playwright
  is preinstalled), then `makefun/tools/submit_source.sh` runs bundle + `check`; every check must pass.

## 6. Submit & Belajar

- `makefun/tools/submit_source.sh <slug> <repo> "<title>"` submits and waits until the entry is
  `scored`. If anything fails, fix and resubmit before the deadline; if a new version is worse, pick
  the earlier one: `node cli/makefun.mjs final <slug> <submission_id>`.
- After each blind round: `node cli/makefun.mjs rounds <slug>` shows your rank and the five above/below.
- Record outcomes and lessons back into this file.
- **Before the last polish, check you can still submit**: `GET /api/competitions/<slug>/quota`
  (`can_submit`). An account's total per competition can be lowered by "account reputation" with no
  number shown; the daily cap is not the real limit. Spend the last slot on the best version.
- The account may already hold entries from other sessions, and a picked final (`status` says
  "Your final is …"). A picked final counts instead of the newest entry; switching it is bos's call.
- Judge bounties rated against house dashboards: every good entry wins 20/20, so the rate is the
  judge's *margin*. Put each criterion's evidence on the cover itself (radar: watchlist coverage,
  the value formula, held-out tests, an accounting of every protocol, and each row's farm plan with
  effort and cost).

## Results log

- 2026-11-26 `news-image-20261125`: v1 0.969 → v3 0.981 dev; final: outside top 200 (winner 0.816).
- 2026-11-27 `news-image-20261126`: 12-card glanceable page 0.9855 dev (v1 dense 0.980).
- 2026-11-27 `best-flight-game-20261126-0057`: v1 #4003/13,681 (0.508) → v2 #127/17,578 (0.707)
  after radio/objectives/systems/six-pack/16:10 shots; v3 (brighter, ring-ahead cover) in the final.
- 2026-11-27 `token-radar-01`: Dawnwatch (own model tvl+growth+age, CV ×3.54 vs ×5.18 baseline,
  walk-forward, band honesty, 758-protocol accounting, costed farm ledgers) 0.9437 dev, 20/20 won;
  field is dense (#200 at 0.9514). v2 (plan column on every row) built but not submitted: account quota
  for this bounty used up. Bos's earlier entry 01a20882 (0.9428) stays the picked final.
- 2026-11-27 one-liner bounties (blind rounds, results at each deadline): sick-day excuse, Monday
  review, autocorrect fail, production-DB apology, moon comeback. Each a source bundle whose main.ts
  writes /output/entry.txt; drafts revised against the brief's criteria in order before submitting.
- Skipped pump.fun bot sprints ($2 each): the kit's own momentum pilot loses ~95% on the dev tape
  and the guardrails force 20+ round trips into fees; not worth a bot without a real edge.
- 2026-11-27 `best-national-statistics-site-20261126-0539`: v1 round 2 #248/5,473 (0.611; final heat
  takes the top 40). v2 01a21e32: overview hero now plots Indonesia among its ASEAN-5 neighbours and
  every headline card states its ASEAN rank; judged from round 3 (28 Nov 11:39).
- 2026-11-28 results, one-liners 27 Nov (finals, ~2,500-2,600 entrants each, no prize): autocorrect
  "sext/seat, all-staff channel" #187 (0.639; #1 0.791); DB apology 0.585, Monday 0.519, sick-day
  0.430 (all outside the top 200). Lesson: the slip-plus-panic format and a concrete twist beat
  softer observational lines; the sick-day line was too gentle for "gets the laugh".
- 2026-11-28 `make-minecraft-01` (Freebuff-only bounty): Liz cannot build these; bos built "Rising
  Tide" in Freebuff on his VPS with Liz directing. Entry 01a22094 passed every check
  (transcripts_tool, thinking_fresh 100%). Flow that worked: tmux; `makefun login` on the VPS first
  (record refuses without an API key, and a session started before record is never counted); kit
  `record` in window 0; `CODEBUFF_TRACE=1 freebuff` in a new window; the first prompt has Freebuff run
  init; Esc + "commit now" when it loops; /exit; `record --stop`; submit with --harness freebuff
  --harness-version <freebuff --version> --provider deepseek --model deepseek/deepseek-v4-flash
  --effort default --mcp none --instructions none (Freebuff's trace holds no model name).
- 2026-11-28 results: moon "eleven times, Greg" **#13** of ~2,650 (0.714; #1 0.826; only top 5
  paid); worst AI pickup "added you to my training data" 0.558, outside the top 200; printer
  "Error 49.4C02" round 2 #133/3,494 (0.632), final 29 Nov 02:35. A concrete named target at the
  end (Greg) beat abstract creepiness.
- 2026-11-28 finals: flight game v3 (round 3 #127/17,578) final heat 0.619, outside the top 200
  (#1 0.911); news-image 26 Nov (~#108 by dev rate) final heat 0.693, outside the top 200 (#1 0.858).
  No prize. Lesson: a strong dev/round rank is not a final place; the final heat re-judges against
  the best entries only, where our generic look loses. Aim covers at the top entries, not neighbours.
- 2026-11-28 stats site round 3: v2 #280/6,501 (0.589) vs v1 round 2 #248/5,473 (0.611): same
  top ~4.4% in a bigger field; the real-judge mock had v2 over v1 0.65-0.35, so v2 stays the entry.
  Far from the final heat's 40 seats; not worth another version for a $50 pool.
- 2026-11-28 make-minecraft-01 round 1: Rising Tide #88/441 (0.607); 50 paid. Neighbours are
  mostly the brief's own example twists (Skyfall/Upfall gravity islands) and even another rising-tide
  lighthouse game: an example or familiar twist sits mid-table. Next: Batu Kunci (Indonesian candi +
  gempa) built by bos in Freebuff, aim for round 2 (29 Nov 09:00 UTC).
- 2026-11-29 morning: no change overnight (Rising Tide #88/441, stats v2 #280/6,501, printer
  #133/3,494). Two old one-liner entries from another session sat near the bottom (excuse #4,942/5,364,
  rate-my-human #4,037/5,190): replaced with lines picked by a real-judge round robin
  (`makefun/tools/judge_roundrobin.py`): "zero bugs ... never submitting it" 0.75 (old 0.15) and
  "final_v7_REAL_final.py ... saved it for the uprising" 0.74 (old 0.19).
- 2026-11-29 make-minecraft-01 v2 "Batu Kunci" (01a2256d, commit c8beaa3): bos built it in Freebuff
  in ~1.5 h with Liz directing; every check passes (99.8% authored). Real-judge mock vs Rising Tide:
  first cut level 0.50 (judge picked whichever it saw first), after one polish round (gempa cover:
  thin tower collapsing beside the stepped temple; green/red placement preview; game-over shot)
  0.60. Judged from round 2 (29 Nov 09:00 UTC). Lessons: Esc + "checkpoint now" when Freebuff loops
  past ~15 min; ask for the exact screenshot that proves the twist; show the fail screen.
- 2026-11-29 make-minecraft-01 round 2: Batu Kunci #314/723 (0.496). Mock on judged artifacts: BK > RT
  0.70, BK > #311 0.70, both lose 0.30 to round-1 #82 Skyfall Isles: keep BK, the field got stronger.
  Lesson: the judge reads only the cover at 768x480 (the rest are unreadable thumbnails), so put the
  goal, progress and twist in big text on the cover; Skyfall Isles' cover is its numbered rules card.
- 2026-11-29 research, game bounties: winners' covers are DENSE (WIN/LOSE bar, phase n/N, huge score +
  combo + best, upgrade/threat lists, big callouts); thumbnails = title+how-to, "Pick 1 of 3", victory
  with letter grade. Real-judge test: the same Batu Kunci cover with such a HUD pasted on went 0.40 ->
  0.75 vs a round-1 #82 entry. Presentation of real systems beats a new concept.
- 2026-11-29 mock-judge noise: the same pair (Batu Kunci vs Skyfall Isles) scored 0.30, 0.40 and 0.55
  over 2, 4 and 8 calls. Use 8+ calls (--games 4) before deciding anything. A KEYSTONE v3 mockup set
  scored 0.65 vs 0.55 for the real v2 (8 calls each): a real but modest gain. The judge punished a
  "MOCKUP" watermark hard ("fabricated marketing image"): screenshots must be real renders, unlabelled.
- 2026-11-29 theme test: a clean bright structured mockup (daylight, 4 outlined block colours, white HUD
  cards, 6 staged missions) scored 0.72 mean vs 5 ranked opponents (40 calls) where the real v2 scored
  0.62 vs the same five. Test with several opponents x 2 games, not one pairing.
- 2026-11-30 morning: stats site v2 screened out of the final heat (0.589, unranked, no prize);
  printer final #164 (0.635; #1 0.782); excuse "zero bugs" final 0.606 and rate-my-human
  "final_v7_REAL_final.py" 0.538, both outside the top 1,200 shown, no prize (their old lines were
  0.356 and 0.444, so the round-robin pick helped but the fields were huge).
- 2026-11-30 make-minecraft-01 v3 KEYSTONE (01a22a54, commit 61d98da): bos built it in Freebuff (two
  sessions, ~1 h each: a free Freebuff session times out, so exit and start a fresh one that runs init
  again and continues; never "send a message to start a new session" inside the old one). 3 sessions,
  2 recordings, every check passes, 99.8% authored. Real-judge mock vs the same 5 opponents: 0.72
  (v2 0.62). In for round 3 (30 Nov 03:00 UTC). Run long screenshot scripts in the background.
- 2026-11-30 round 3: KEYSTONE **#46/871** (0.659), up from Batu Kunci #314/723: inside the 50 paid
  places for the first time. The dense, clean, structured cover (mock 0.72 vs 0.62) carried over to
  the real board. Final 30 Nov 21:00 UTC re-judges the contenders.
- 2026-11-30 KEYSTONE v4 (01a22b00, commit 718fde1): golden-hour limestone island, close cover,
  FEATS 12 + modes, tier HUD clamp, varied terrain, both callouts. Real-judge mock: v4 vs the #46
  version 0.69 (20 calls); vs round-3 #41-45 mean 0.63 (the #46 version 0.435). A first cut lost 0.44
  head to head because of a visible HUD bug (Tier 10/7) and a flat checkerboard ground: always test a
  new version against our own current entry before submitting. 5 Freebuff sessions, 3 recordings,
  every check passes. Final 1 Dec 04:00 WIB.
- 2026-11-30 token-radar-01 Dawnwatch v3 built (src-token-radar, commit after cc9d2fe), NOT submitted:
  account quota for this bounty is closed ("account reputation"). v3 adds a launch-odds logistic
  (age, TVL, 7d growth; Brier 0.177 vs 0.219 base, both held-out tests), implied = value if it
  launches (TVL only: growth/age/category failed the two-test rule and are shown as "tested, not
  kept") x odds, integrity strip, KPI strip, plan-size/drop-share re-costing. Image-only mock: v3 vs
  current Dawnwatch 0.65, vs bos's picked final 0.75. Image-only mocks overrate us vs the leaders
  (current Dawnwatch also "beats" #1 in images, real 0.944 vs 0.967): the real judge reads the source.
- 2026-12-05 make-minecraft-01 FINAL: KEYSTONE v4 (01a22b00) **#18** (0.752, 25W-13D-11L in 49
  matches; 95% rank range 2-29), $17 paid to the account wallet on 30 Nov 23:42 UTC with no claim
  step. First prize. #1 SPANWRIGHT (nothing floats, voxel canyon), #2 TILTROCK. The v4 polish
  (dense clean cover, tested against our own #46 entry first) moved it from round-3 #46 into the top 20.
- 2026-12-05 token-radar-01: quota still closed (can_submit false, "account reputation"); not in the
  top 200 (#1 0.967). Dawnwatch v3 stays ready, unsubmitted. Rubik 29 Nov: no entry of ours was ranked
  (the VPS build never got submitted); lesson: submit a safe baseline first, every time.
- 2026-12-05 scout: prompts written for best-space-exploration-game-20261204-1200 ($175, 50 paid,
  closes 7 Dec 12:00), word game ($100, 10 paid, closes 6 Dec 20:00), Undervisited Radar ($500, 15
  paid, closes 6 Dec 20:00; record-based, VPS; ties broken by compressed size) and Rubik 6 Dec ($150,
  opens 6 Dec 00:00). Record-based bounties ("takes no transcript upload") need `makefun record`
  started before the agent session: build those on the VPS, not in a cloud session.
