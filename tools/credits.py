from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.connect_over_cdp('http://127.0.0.1:9333'); page=next(pg for c in b.contexts for pg in c.pages if 'free-creation' in pg.url)
    t=page.context.new_page(); t.goto('https://jaderoad.com.cn/layout/free-creation'); t.wait_for_timeout(2500)
    t.locator("button[class*='_userCenter']").click(); t.wait_for_timeout(800); t.get_by_text('积分使用明细').click(); t.wait_for_timeout(3000)
    rows=t.locator('.ant-table-tbody tr').all()
    s=t.inner_text('body'); i=s.find('图片消耗'); print(s[i:i+120].replace('\n',' '))
    for r in rows[:8]:
        c=r.locator('td').all_inner_texts()
        if len(c)>=7: print(c[1], c[3], c[5], c[6], '|', c[4][-60:].replace('\n',' '))
    t.close()
