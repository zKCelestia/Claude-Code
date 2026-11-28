#!/usr/bin/env python3
"""Round robin of text candidates with the real judge: python3 makefun/tools/judge_roundrobin.py <kit>/RULES.txt candidates.json
(candidates.json maps a short name to each line). Plays one judge_ab game for every pair and ranks by mean share."""
import itertools, subprocess, sys, json
rules, cands = sys.argv[1], json.load(open(sys.argv[2]))
score = {k: 0.0 for k in cands}; n = {k: 0 for k in cands}
for a, b in itertools.combinations(cands, 2):
    out = subprocess.run(["python3", "/home/user/Claude-Code/makefun/tools/judge_ab.py", "--rules", rules, "--a-text", cands[a], "--b-text", cands[b], "--effort", "medium"], capture_output=True, text=True).stdout
    last = [l for l in out.splitlines() if l.startswith("score over")][-1]
    sa, sb = float(last.split("A ")[1].split()[0]), float(last.split("B ")[1].split()[0])
    score[a] += sa; score[b] += sb; n[a] += 1; n[b] += 1
    print(f"{a} vs {b}: {sa:.2f}-{sb:.2f}", flush=True)
for k in sorted(cands, key=lambda k: -score[k] / n[k]):
    print(f"{score[k] / n[k]:.3f}  {k}: {cands[k]}")
