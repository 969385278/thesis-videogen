"""Set settings, type one prompt, verify cost, send it, then watch the conversation for ~40s (no further clicks)."""
import sys, time
from playwright.sync_api import sync_playwright

PROMPT = sys.argv[1]
EXPECT_COST = "积分：30"


def pick(page, label, option):
    inp = page.get_by_role("combobox", name=label).first
    inp.locator("xpath=ancestor::div[contains(@class,'ant-select')][1]").click(timeout=3000)
    page.wait_for_timeout(400)
    page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option", has_text=option).first.click()
    page.wait_for_timeout(400)


with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = next(pg for c in b.contexts for pg in c.pages if "free-creation" in pg.url)
    page.bring_to_front()
    pick(page, "国家地区", "中国大陆")
    pick(page, "视频模型", "Seedance 2.0-玉路AI版")
    pick(page, "画面比例", "16:9")
    pick(page, "分辨率", "720p")
    pick(page, "视频时长", "5s")
    cost = page.get_by_text("积分：").first.inner_text().strip()
    print("cost label:", cost)
    if cost != EXPECT_COST:
        sys.exit("cost mismatch, aborting")
    box = page.get_by_placeholder("描述你想制作的视频，或继续调整创意和脚本…")
    box.fill(PROMPT)
    page.wait_for_timeout(300)
    page.get_by_role("button", name="发送消息").click()
    print("sent at", time.strftime("%H:%M:%S"))
    for i in range(8):
        page.wait_for_timeout(5000)
    page.screenshot(path=r"F:\workspace\thesis-videogen\inspect\after_send.png")
    main = page.locator("main").first if page.locator("main").count() else page.locator("body")
    print(main.inner_text()[-3000:])
