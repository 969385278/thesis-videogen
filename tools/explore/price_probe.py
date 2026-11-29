"""Change settings (no generation) and read the 积分 label for each combo to learn pricing."""
from playwright.sync_api import sync_playwright


def pick(page, label, option):
    inp = page.get_by_role("combobox", name=label).first
    inp.locator("xpath=ancestor::div[contains(@class,'ant-select')][1]").click(timeout=3000)
    page.wait_for_timeout(400)
    page.locator(".ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option", has_text=option).first.click()
    page.wait_for_timeout(500)


def cost(page):
    return page.get_by_text("积分：").first.inner_text()


with sync_playwright() as p:
    browser = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = next(pg for ctx in browser.contexts for pg in ctx.pages if "jaderoad" in pg.url)
    for model in ["Seedance 2.0-玉路AI版", "MiniMax-玉路AI版"]:
        pick(page, "视频模型", model)
        for res in ["480p", "720p"]:
            try:
                pick(page, "分辨率", res)
            except Exception:
                print(model, res, "n/a"); continue
            for dur in ["5s", "12s"]:
                try:
                    pick(page, "视频时长", dur)
                    print(model, res, dur, cost(page))
                except Exception as e:
                    print(model, res, dur, "n/a")
    # leave a sensible state: Seedance 2.0, 16:9, 480p, 5s
    pick(page, "视频模型", "Seedance 2.0-玉路AI版")
    pick(page, "画面比例", "16:9")
    pick(page, "分辨率", "480p")
    pick(page, "视频时长", "5s")
    print("final:", cost(page))
