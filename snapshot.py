"""Daily star snapshot of AI-skill repos -> data/stars/YYYY-MM-DD.json (UTC date).
Sources: GitHub topic searches + data/seed.txt. Env GITHUB_TOKEN recommended."""
import datetime, json, os, time, urllib.parse, urllib.request

H = {"Accept": "application/vnd.github+json", "User-Agent": "insight-desk"}
if os.environ.get("GITHUB_TOKEN"):
    H["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]

def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print("retry", url[:90], e); time.sleep(5)
    return None

out = {}
def add(r):
    out[r["full_name"]] = {"stars": r["stargazers_count"], "forks": r["forks_count"],
        "created": r["created_at"][:10], "pushed": r["pushed_at"][:10],
        "desc": (r.get("description") or "")[:200]}

topics = ["agent-skills", "claude-skills", "claude-code-skills", "claude-code-plugin",
          "claude-code", "codex-skills", "ai-agent-skills", "skill"]
cut = (datetime.date.today() - datetime.timedelta(days=45)).isoformat()
queries = [f"topic:{t}" for t in topics] + [f"topic:{t} created:>{cut}" for t in topics[:5]] \
        + [f"skill in:name,description claude created:>{cut}", "agent skill in:description stars:>2000"]
for q in queries:
    for page in (1, 2, 3):
        d = get("https://api.github.com/search/repositories?" + urllib.parse.urlencode(
            {"q": q, "sort": "stars", "order": "desc", "per_page": 100, "page": page}))
        time.sleep(2.5)
        if not d or not d.get("items"): break
        for r in d["items"]: add(r)
        if len(d["items"]) < 100: break
for name in open("data/seed.txt").read().split():
    if name not in out:
        r = get("https://api.github.com/repos/" + name)
        if r and "full_name" in r: add(r)
os.makedirs("data/stars", exist_ok=True)
day = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
json.dump(out, open(f"data/stars/{day}.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(day, len(out), "repos")
