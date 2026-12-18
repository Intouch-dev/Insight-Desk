"""Render a 21-card Thai infographic PNG from a JSON spec.
python3 render.py spec.json
spec: {"title","line2","sub","out","rows":[{"name","emoji","desc","value","bar"}]*21}  (value = text, bar = number for bar length)"""
import json, os, shutil, subprocess, sys
spec = json.load(open(sys.argv[1]))
fonts = os.path.abspath("node_modules/@fontsource/noto-sans-thai/files")
if not os.path.isdir(fonts):
    subprocess.run(["npm", "i", "@fontsource/noto-sans-thai"], check=True, capture_output=True)
css = "".join(f"@font-face{{font-family:T;font-weight:{w};src:url(file://{fonts}/noto-sans-thai-{s}-{w}-normal.woff2);unicode-range:{u}}}"
              for w in (500, 700, 800) for s, u in (("thai", "U+0E00-0E7F"), ("latin", "U+0000-00FF")))
C = ["#d9714e", "#3563d6", "#378b3c", "#6d4bb5", "#b08a22", "#c93c45", "#218a80"]
R = spec["rows"]; mx = max(r["bar"] for r in R) or 1
cols = ""
for k, (t, bg) in enumerate([("🏆 อันดับ 1 ถึง 7", "#d9633c"), ("⚡ อันดับ 8 ถึง 14", "#2f62e0"), ("🚀 อันดับ 15 ถึง 21", "#2e8b34")]):
    c = f'<div class=col><div class=h style="background:{bg}">{t}</div>'
    for j, r in enumerate(R[k*7:k*7+7]):
        x = C[(j + k) % 7]
        c += (f'<div class=c style="border-color:{x}"><div class=t><b style="background:{x}">{k*7+j+1}</b>{r["name"]}</div>'
              f'<div class=m><i>{r["emoji"]}</i><p>{r["desc"]}</p></div><div class=b><u><s style="width:{max(2, r["bar"]/mx*100):.1f}%;background:{x}"></s></u><em>{r["value"]}</em></div></div>')
    cols += c + "</div>"
html = ("<meta charset=utf-8><style>" + css + """*{box-sizing:border-box;margin:0}body{width:893px;background:#050505;font-family:T;padding:30px 16px 16px}
.top{display:flex;gap:22px;align-items:center;justify-content:center}.logo{width:74px;height:74px;border-radius:20px;background:#d97757;font-size:40px;display:flex;align-items:center;justify-content:center}
h1{font-size:37px;color:#fff;font-weight:800;line-height:1.3}h1 span{display:block;color:#e07a5a;font-size:34px}
.sub{color:#fff;text-align:center;font-size:16px;margin:8px 0 12px;font-weight:500}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:9px}.col{display:flex;flex-direction:column;gap:9px}
.h{color:#fff;text-align:center;border-radius:8px;padding:4px;font-weight:700;font-size:16px}
.c{background:#fff;border:3px solid;border-radius:14px;padding:8px 9px;height:119px;display:flex;flex-direction:column;justify-content:space-between}
.t{display:flex;align-items:center;gap:8px;font-weight:800;font-size:16.5px;color:#111;white-space:nowrap}
.t b{color:#fff;border-radius:50%;width:25px;height:25px;display:flex;align-items:center;justify-content:center;font-size:13px;flex:none}
.m{display:flex;gap:7px;align-items:center}.m i{font-style:normal;font-size:34px;width:43px;text-align:center;flex:none}.m p{font-size:12px;line-height:1.5;color:#222;font-weight:500}
.b{display:flex;align-items:center;gap:8px}.b u{flex:1;height:8px;background:#e6e6e6;border-radius:5px;overflow:hidden}.b s{display:block;height:100%;border-radius:5px}.b em{font-style:normal;font-weight:700;font-size:13.5px;color:#111;min-width:64px;text-align:right;white-space:nowrap}
</style><div class=top><div class=logo>✨</div><h1>""" + spec["title"] + "<span>" + spec["line2"] + "</span></h1></div><div class=sub>" + spec["sub"] + "</div><div class=g>" + cols + "</div>")
open("render_tmp.html", "w").write(html)
from playwright.sync_api import sync_playwright
exe = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    g = b.new_page(viewport={"width": 893, "height": 900}, device_scale_factor=2)
    g.goto("file://" + os.path.abspath("render_tmp.html")); g.wait_for_timeout(500)
    g.screenshot(path=spec["out"], full_page=True)
os.remove("render_tmp.html"); print("wrote", spec["out"])
