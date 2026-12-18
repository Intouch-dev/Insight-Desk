"""Send a text + images to LINE through the Messaging API (push message).

Env: LINE_CHANNEL_TOKEN (secret). LINE_USER_ID optional: if set -> push to that user only (test);
if empty -> broadcast to everyone who added the bot. Never commit secrets.
Usage: python send_line.py "caption" images/a.png images/b.png ...
Images must already be pushed to the public repo: LINE fetches them by URL.
"""
import json, os, sys, urllib.request

repo = os.environ.get("GITHUB_REPOSITORY", "Intouch-dev/Insight-Desk")
branch = os.environ.get("GITHUB_REF_NAME", "main")
base = f"https://raw.githubusercontent.com/{repo}/{branch}/"

token = os.environ["LINE_CHANNEL_TOKEN"]
to = os.environ.get("LINE_USER_ID", "").strip()
caption, files = sys.argv[1], sys.argv[2:]

msgs = [{"type": "text", "text": caption}]
for f in files:
    url = base + f.replace(os.sep, "/")
    msgs.append({"type": "image", "originalContentUrl": url, "previewImageUrl": url})
if len(msgs) > 5:
    sys.exit("LINE allows at most 5 messages per push")

if to:
    url_api, body = "https://api.line.me/v2/bot/message/push", {"to": to, "messages": msgs}
else:
    url_api, body = "https://api.line.me/v2/bot/message/broadcast", {"messages": msgs}
req = urllib.request.Request(
    url_api,
    data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json", "Authorization": f"Bearer {token}"},
)
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("sent", r.status)
except urllib.error.HTTPError as e:
    sys.exit(f"LINE error {e.code}: {e.read().decode()}")
