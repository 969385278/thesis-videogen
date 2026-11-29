"""Reply to the platform agent to generate, then poll until a new <video> appears; download it."""
import sys, time, urllib.request, os
from playwright.sync_api import sync_playwright

REPLY = sys.argv[1]
OUTNAME = sys.argv[2]
OUTDIR = r"F:\workspace\thesis-videogen\videos"

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = next(pg for c in b.contexts for pg in c.pages if "free-creation" in pg.url)
    before = set(page.eval_on_selector_all("video", "vs => vs.map(v => v.currentSrc || v.src)"))
    page.get_by_placeholder("描述你想制作的视频，或继续调整创意和脚本…").fill(REPLY)
    page.get_by_role("button", name="发送消息").click()
    print("replied at", time.strftime("%H:%M:%S"))
    src = None
    for i in range(120):  # up to 20 min
        page.wait_for_timeout(10000)
        now = [s for s in page.eval_on_selector_all("video", "vs => vs.map(v => v.currentSrc || v.src)") if s and s not in before]
        if now:
            src = now[-1]
            break
        if i % 6 == 0:
            print(time.strftime("%H:%M:%S"), page.locator("body").inner_text()[-300:].replace("\n", " | "))
    page.screenshot(path=r"F:\workspace\thesis-videogen\inspect\after_gen.png")
    print("tail:", page.locator("body").inner_text()[-1500:])
    if not src:
        sys.exit("no video yet")
    print("video src:", src)
    os.makedirs(OUTDIR, exist_ok=True)
    data = page.request.get(src).body()
    with open(os.path.join(OUTDIR, OUTNAME), "wb") as f:
        f.write(data)
    print("saved", OUTNAME, len(data), "bytes")
