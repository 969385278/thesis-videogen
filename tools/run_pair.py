"""Run one experiment condition end to end on Jade Road free-creation.

usage: python -u run_pair.py <group> <A|B> <image> <prompt>
New conversation -> settings (CN, Seedance 2.0, 16:9, 720p, 5s; verify 积分：30) -> upload first frame ->
send prompt -> save platform's plan -> confirm -> wait for video -> download. Logs to results/<group><cond>.log.
"""
import sys, time, os, json
from playwright.sync_api import sync_playwright

group, cond, image, prompt = sys.argv[1:5]
ROOT = r"F:\workspace\thesis-videogen"
RES = os.path.join(ROOT, "results")
VID = os.path.join(ROOT, "videos")
os.makedirs(RES, exist_ok=True); os.makedirs(VID, exist_ok=True)
tag = f"{group}{cond}"
CONFIRM = {"A": "开始生成", "B": "请严格按我上面的原文描述生成，不要扩写、不要增加动作或镜头运动，直接生成"}[cond]
BOX = "描述你想制作的视频，或继续调整创意和脚本…"


def log(*a):
    msg = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print(msg, flush=True)
    with open(os.path.join(RES, tag + ".log"), "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def pick(page, label, option):
    inp = page.get_by_role("combobox", name=label).first
    inp.locator("xpath=ancestor::div[contains(@class,'ant-select')][1]").click(timeout=5000)
    page.wait_for_timeout(500)
    dd = ".ant-select-dropdown:not(.ant-select-dropdown-hidden)"
    opt = page.locator(f"{dd} .ant-select-item-option[title='{option}']")
    for top in [0, 100, 200, 300, 400, 600]:
        page.evaluate("([sel, y]) => document.querySelectorAll(sel).forEach(h => h.scrollTop = y)", [f"{dd} .rc-virtual-list-holder", top])
        page.wait_for_timeout(250)
        if opt.count():
            opt.first.click(timeout=5000)
            page.wait_for_timeout(400)
            return
    raise RuntimeError(f"option {option} not found for {label}")


def chat_text(page):
    return page.locator("body").inner_text()


def wait_reply(page, prev_len, timeout_s=180):
    """Wait until body text grows and then stays stable for 6s."""
    t0 = time.time(); last = None; stable = 0
    while time.time() - t0 < timeout_s:
        page.wait_for_timeout(2000)
        s = chat_text(page)
        if len(s) > prev_len + 20 and "正在思考" not in s[prev_len:]:
            if s == last:
                stable += 1
                if stable >= 3:
                    return s
            else:
                stable = 0
            last = s
    return chat_text(page)


with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9333")
    page = b.contexts[0].new_page()
    page.goto("https://jaderoad.com.cn/layout/free-creation")
    page.wait_for_timeout(3000)
    if "想做什么样的视频" not in chat_text(page):
        page.mouse.click(420, 40)
        page.wait_for_timeout(800)
        page.get_by_text("新对话").first.click(timeout=5000)
        page.wait_for_timeout(1500)
    log("new conversation; empty state:", "想做什么样的视频" in chat_text(page))

    pick(page, "国家地区", "中国大陆")
    pick(page, "视频模型", "Seedance 2.0-玉路AI版")
    pick(page, "画面比例", "16:9")
    pick(page, "分辨率", "720p")
    pick(page, "视频时长", "5s")
    cost = page.get_by_text("积分：").first.inner_text().strip()
    log("cost", cost)
    if cost != "积分：30":
        sys.exit("cost mismatch")

    page.locator("input[type=file]").first.set_input_files(image)
    page.wait_for_timeout(6000)
    page.screenshot(path=os.path.join(RES, tag + "_uploaded.png"))
    log("uploaded", image)

    before_videos = set(page.eval_on_selector_all("video", "vs => vs.map(v => v.currentSrc || v.src)"))
    n0 = len(chat_text(page))
    page.get_by_placeholder(BOX).fill(prompt)
    page.get_by_role("button", name="发送消息").click()
    log("sent prompt:", prompt)
    plan = wait_reply(page, n0)
    plan_tail = plan[n0 - 200 if n0 > 200 else 0:]
    with open(os.path.join(RES, tag + "_plan.txt"), "w", encoding="utf-8") as f:
        f.write(plan_tail)
    log("plan saved")

    n1 = len(chat_text(page))
    reply = plan[n0:]
    if "任务 ID" in reply or "任务ID" in reply or "已提交" in reply:
        log("platform submitted directly; NOT sending confirm")
    elif any(k in reply for k in ["生成吗", "直接生成", "确认", "开始生成", "提交生成", "马上提交"]):
        page.get_by_placeholder(BOX).fill(CONFIRM)
        page.get_by_role("button", name="发送消息").click()
        log("confirmed:", CONFIRM)
    else:
        log("unclear reply, stopping without confirm:", reply[-300:].replace("\n", " | "))
        sys.exit("unclear")

    page.wait_for_timeout(8000)
    with open(os.path.join(RES, tag + "_chat.txt"), "w", encoding="utf-8") as f:
        f.write(chat_text(page)[n0:])
    log("SUBMITTED")
    page.close()
    sys.exit(0)  # videos are collected from 素材库 by fetch_library.py
    src = None
    for i in range(150):  # up to 25 min
        page.wait_for_timeout(10000)
        vids = [s for s in page.eval_on_selector_all("video", "vs => vs.map(v => v.currentSrc || v.src)")
                if s and s not in before_videos and "learnvideo" not in s]
        if vids:
            src = vids[-1]; break
        s = chat_text(page)
        if "未成功" in s[n1:] or "失败" in s[n1:]:
            log("FAILED:", s[n1:][-600:].replace("\n", " | "))
            break
        if i % 6 == 0:
            log("waiting...", s[-160:].replace("\n", " | "))
    with open(os.path.join(RES, tag + "_chat.txt"), "w", encoding="utf-8") as f:
        f.write(chat_text(page)[n0:])
    page.screenshot(path=os.path.join(RES, tag + "_final.png"))
    if not src:
        sys.exit("no video")
    data = page.request.get(src).body()
    out = os.path.join(VID, f"{group}-{cond}.mp4")
    with open(out, "wb") as f:
        f.write(data)
    log("saved", out, len(data), "bytes", src)
