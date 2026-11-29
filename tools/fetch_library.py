"""Poll 素材库 -> 我的视频 and download videos created after a given time.

usage: python -u fetch_library.py <since HH:MM:SS> <expected_count> <name1> <name2> ...
Videos are matched to names in creation-time order (oldest first).
"""
import sys, os, re, time
from playwright.sync_api import sync_playwright

since, expected = sys.argv[1], int(sys.argv[2])
names = sys.argv[3:]
VID = r"F:\workspace\thesis-videogen\videos"
os.makedirs(VID, exist_ok=True)

JS = """
() => Array.from(document.querySelectorAll('video')).map(v => {
  let el = v, txt = '';
  for (let i = 0; i < 6 && el; i++) { el = el.parentElement; if (el && /\\d{4}\\/\\d{2}\\/\\d{2}/.test(el.innerText)) { txt = el.innerText; break; } }
  const m = txt.match(/(\\d{4}\\/\\d{2}\\/\\d{2} \\d{2}:\\d{2}:\\d{2})/);
  return [v.currentSrc || v.src, m ? m[1] : ''];
})
"""

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    ctx = b.contexts[0]
    t = ctx.new_page()
    for attempt in range(60):  # up to ~60 min
        t.goto("https://jaderoad.com.cn/layout/material-library")
        t.wait_for_timeout(4000)
        items = [(s, ts) for s, ts in t.evaluate(JS) if s and "learnvideo" not in s and ts]
        new = sorted([(ts, s) for s, ts in items if ts.split(" ")[1] >= since and ts.startswith("2026/11/29")])
        print(time.strftime("%H:%M:%S"), f"found {len(new)}/{expected}", [ts for ts, _ in new], flush=True)
        if len(new) >= expected:
            for (ts, s), name in zip(new, names):
                data = t.request.get(s).body()
                with open(os.path.join(VID, name), "wb") as f:
                    f.write(data)
                print("saved", name, ts, len(data), "bytes", flush=True)
            break
        t.wait_for_timeout(60000)
    t.close()
