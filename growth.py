"""Compare latest snapshot with one >=6 days older. Writes data/growth-latest.json:
gained (most new stars), pct (fastest % growth), new (created <=30d, by total stars), popular (total stars)."""
import datetime, glob, json, os
fs = sorted(glob.glob("data/stars/*.json"))
if not fs: raise SystemExit("no snapshots")
latest_f = fs[-1]; now = json.load(open(latest_f))
day = lambda f: datetime.date.fromisoformat(os.path.basename(f)[:-5])
old_f = None
for f in fs[:-1]:
    if (day(latest_f) - day(f)).days >= 6: old_f = f  # closest to 7 days wins (list is sorted)
old = json.load(open(old_f)) if old_f else {}
rows = []
for n, v in now.items():
    o = old.get(n)
    d = dict(name=n, stars=v["stars"], forks=v["forks"], created=v["created"], desc=v["desc"])
    if o:
        d["gained"] = v["stars"] - o["stars"]; d["start"] = o["stars"]
        d["pct"] = round(100 * d["gained"] / max(o["stars"], 1), 1)
    rows.append(d)
age = lambda d: (day(latest_f) - datetime.date.fromisoformat(d["created"])).days
res = {"latest": os.path.basename(latest_f)[:-5], "compared_with": os.path.basename(old_f)[:-5] if old_f else None}
have = [r for r in rows if "gained" in r]
res["gained"] = sorted(have, key=lambda r: -r["gained"])[:40]
res["pct"] = sorted([r for r in have if r["start"] >= 300 and r["gained"] >= 100], key=lambda r: -r["pct"])[:40]
res["new"] = sorted([r for r in rows if age(r) <= 30 and r["stars"] >= 200 and r["forks"] >= 0.02 * r["stars"]], key=lambda r: -r["stars"])[:40]
res["popular"] = sorted(rows, key=lambda r: -r["stars"])[:40]
json.dump(res, open("data/growth-latest.json", "w"), ensure_ascii=False, indent=1)
print(res["latest"], "vs", res["compared_with"], {k: len(v) for k, v in res.items() if isinstance(v, list)})
