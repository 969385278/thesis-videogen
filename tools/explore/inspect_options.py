"""Open each settings dropdown (read-only), print its options, then close it with Escape."""
from playwright.sync_api import sync_playwright

LABELS = ["国家地区", "视频模型", "画面比例", "分辨率", "视频时长"]

with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = next(pg for ctx in browser.contexts for pg in ctx.pages if "jaderoad" in pg.url)
    for label in LABELS:
        inp = page.locator(f"input[aria-label='{label}'], input[placeholder='{label}']").first
        if inp.count() == 0:
            # fall back: select by the search input whose accessible name matches
            inp = page.get_by_role("combobox", name=label).first
        try:
            inp.locator("xpath=ancestor::div[contains(@class,'ant-select')][1]").click(timeout=3000)
            page.wait_for_timeout(600)
            opts = page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option").all_inner_texts()
            print(label, "->", opts)
        except Exception as e:
            print(label, "-> ERROR", str(e)[:120])
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
    page.screenshot(path=r"F:\workspace\thesis-videogen\inspect\after_options.png")
