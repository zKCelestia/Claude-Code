import re, html, sys, time, json, urllib.request, urllib.parse, os
from email.utils import parsedate_to_datetime
FEEDS = {
 "JP_taxbill": ("https://news.google.com/rss/search?q=" + urllib.parse.quote("消費税減税 法案 参院") + "&hl=ja&gl=JP&ceid=JP:ja",
   r"(委員会|本会議|参院|参議院).*(可決|否決|採決|成立|廃案)|(審議|質疑).*(再開|合意)|(国民民主|公明).*(賛成|反対|修正|合意)|修正(案|協議|合意)|採決.*(日程|合意|へ)",
   r"可否|どうなる|シナリオ|見通し"),
 "FR_493": ("https://news.google.com/rss/search?q=" + urllib.parse.quote("49.3 Lecornu budget Sécurité sociale") + "&hl=fr&gl=FR&ceid=FR:fr",
   r"(dégain|engag|utilis|recour|activ|déclench|annonc|décid|tranch).{0,40}49[.,]3|49[.,]3.{0,40}(dégainé|engagé|activé|déclenché|annoncé|ce (lundi|mardi|mercredi|jeudi|vendredi|samedi))|renonc.{0,30}49[.,]3",
   r"scénario|pourrait|faut-il|tous les"),
}
seen_path = os.environ.get("NEWSPOLL_SEEN", os.path.join(os.path.expanduser("~"), ".delphi_newspoll_seen.json"))
seen = json.load(open(seen_path)) if os.path.exists(seen_path) else {}
def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
def items(t):
    for ti, link, d in re.findall(r"<item>.*?<title>(.*?)</title>.*?<link>(.*?)</link>.*?<pubDate>(.*?)</pubDate>.*?</item>", t, flags=re.S):
        yield html.unescape(ti), link, d
first = not seen
deadline = time.time() + float(sys.argv[1]) if len(sys.argv) > 1 else time.time() + 6900
while time.time() < deadline:
    hits = []
    for k, (url, rx, neg) in FEEDS.items():
        try: t = fetch(url)
        except Exception as e: print("ERR", k, e, flush=True); continue
        s = set(seen.get(k, []))
        for ti, link, d in items(t):
            if ti in s: continue
            s.add(ti)
            try: fresh = time.time() - parsedate_to_datetime(d).timestamp() < 6*3600
            except Exception: fresh = True
            if not first and fresh and re.search(rx, ti) and not re.search(neg, ti):
                hits.append(f"{k} | {d} | {ti} | {link}")
        seen[k] = list(s)
    json.dump(seen, open(seen_path, "w"), ensure_ascii=False)
    if first:
        print(time.strftime("%H:%M:%S", time.gmtime()), "baseline", {k: len(v) for k, v in seen.items()}, flush=True); first = False
    if hits:
        print(time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())); print("\n".join(hits)); sys.exit(0)
    time.sleep(120)
print("no hit; timeout", time.strftime("%H:%M:%S", time.gmtime()))
