"""Connect to the debug Edge and dump the platform page: screenshot + visible text + interactive elements."""
import sys
from playwright.sync_api import sync_playwright

OUT = r"F:\workspace\thesis-videogen\inspect"

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    pages = [pg for ctx in browser.contexts for pg in ctx.pages]
    page = next((pg for pg in pages if "jaderoad" in pg.url), pages[0])
    print("URL:", page.url)
    print("TITLE:", page.title())
    import os
    os.makedirs(OUT, exist_ok=True)
    page.screenshot(path=os.path.join(OUT, "page.png"), full_page=False)
    text = page.inner_text("body")
    print("---- TEXT ----")
    print(text[:4000])
    print("---- CONTROLS ----")
    js = """
    () => Array.from(document.querySelectorAll('button, input, textarea, select, [role=button], [contenteditable=true], [role=tab], [role=radio], [role=combobox]'))
      .filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; })
      .slice(0, 120)
      .map(e => [e.tagName, e.getAttribute('type') || '', (e.innerText || e.value || e.getAttribute('placeholder') || e.getAttribute('aria-label') || '').trim().slice(0, 60), e.className.toString().slice(0, 60)].join(' | '))
    """
    for line in page.evaluate(js):
        print(line)
