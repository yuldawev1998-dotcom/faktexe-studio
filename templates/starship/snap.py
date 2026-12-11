import sys
from playwright.sync_api import sync_playwright
ts=[float(x) for x in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1080,"height":1920})
    msgs=[]; pg.on("console",lambda m:msgs.append(m.text)); pg.on("pageerror",lambda e:msgs.append("ERR "+str(e)))
    pg.goto("file:///home/claude/starship/final/scene.html"); pg.evaluate("window.ready")
    for t in ts:
        pg.evaluate(f"renderAt({t})"); pg.locator("canvas").screenshot(path=f"s_{t:05.2f}.jpg",type="jpeg",quality=85)
    print(msgs[:8]); b.close()
