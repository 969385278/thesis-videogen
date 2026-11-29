from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = next(pg for c in b.contexts for pg in c.pages if "jaderoad" in pg.url)
    page.locator("button[class*='_userCenter']").click()
    page.wait_for_timeout(1200)
    for t in page.locator(".ant-dropdown:not(.ant-dropdown-hidden)").all_inner_texts():
        print(t)
    page.mouse.move(900, 400)
