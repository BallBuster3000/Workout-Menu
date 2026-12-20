"""Shared by the test scripts.
skip_wc: skip the first screen, sign in or skip, so question 1 shows.
finish_onb: get past the first questions the way an existing user without answers is, so a test sees the plain app.
finish_real: answer the questions and finish, the way a new user must."""
PICKS = {'What do you want': 'health', 'How active': 'some', 'What can you use': 'gym', 'careful with': 'none', 'health conditions': 'none', 'How long': '45', 'How many days': '5'}
def skip_wc(pg):
    """The first screen (sign in or skip, DESIGN.md 4w.12) comes before question 1 when sync is on: skip it."""
    if pg.locator('#ov:not([hidden]) .panel .onbn.wcb').count():
        pg.click('#ov .panel .onbn.wcb [data-ob="1"]'); pg.wait_for_timeout(150)
def finish_onb(pg):
    if not pg.locator('#ov:not([hidden]) .panel .onbn').count(): return
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state')||'{}');s.onb=1;s.dv=s.dv||3;localStorage.setItem('wm-state',JSON.stringify(s))}")
    pg.reload(); pg.wait_for_timeout(500)
def finish_real(pg):
    for _ in range(14):
        if not pg.locator('#ov:not([hidden]) .panel .onbn').count(): return
        if pg.locator('[data-obdone]').count():
            pg.click('[data-obdone]'); pg.wait_for_timeout(300); return
        if pg.locator('[data-obbody]').count():
            pg.click('[data-obbody]'); pg.wait_for_timeout(200); continue
        t = pg.inner_text('#ov .panel h2')
        if pg.locator('.panel [data-oa]').count():
            k = next((v for key, v in PICKS.items() if key in t), None)
            pg.click('.panel [data-oa="%s"]' % k if k and pg.locator('.panel [data-oa="%s"]' % k).count() else '.panel [data-oa]')
        pg.click('.panel [data-ob="1"]'); pg.wait_for_timeout(100)
