# Click every control on every screen; collect JS errors and overflow problems.
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb
import os; os.makedirs('out', exist_ok=True)
from playwright.sync_api import sync_playwright
import json,sys
U='http://localhost:8765/index.html'
W=int(sys.argv[1]) if len(sys.argv)>1 else 390
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':W,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.on('dialog',lambda d:d.dismiss())
    pg.goto(U);pg.evaluate("localStorage.clear()");pg.reload();pg.wait_for_timeout(400)
    finish_onb(pg);pg.goto(U+'#account');pg.wait_for_timeout(200)
    if pg.locator('[data-seedyes]').count():pg.click('[data-seedyes]');pg.wait_for_timeout(300)
    base=pg.evaluate("localStorage.getItem('wm-state')")
    # collect routes
    routes=set(['menu','prog','lib','cal','account','history','guide','tips','cooldown','build','howrec'])
    for r in list(routes):
        pg.goto(U+'#'+r);pg.wait_for_timeout(150)
        for h in pg.eval_on_selector_all('a[href^="#"]','e=>e.map(x=>x.getAttribute("href").slice(1))'):routes.add(h)
    for r in [x for x in list(routes) if x.startswith('m-')]:
        pg.goto(U+'#'+r);pg.wait_for_timeout(120)
        for h in pg.eval_on_selector_all('a[href^="#"]','e=>e.map(x=>x.getAttribute("href").slice(1))'):routes.add(h)
    routes=sorted(x for x in routes if x)
    print('routes',len(routes))
    SKIP='[data-resetok],[data-del],[data-delok],[data-export],[data-signout]'
    for r in routes:
        pg.evaluate("s=>{localStorage.setItem('wm-state',s);localStorage.removeItem('wm-active')}",base)
        pg.goto(U+'#'+r)
        # a reload opens Workouts by design, and that change of page can cut Playwright's reload short: load the page afresh then
        try: pg.reload()
        except Exception: pg.goto('about:blank'); pg.goto(U+'#'+r)
        pg.wait_for_timeout(250)
        e0=len(errs)
        ow=pg.evaluate("document.documentElement.scrollWidth")
        if ow>W:issues.append([r,'overflow',ow])
        bad=pg.evaluate("""()=>[...document.querySelectorAll('#app *')].filter(e=>{const b=e.getBoundingClientRect();return b.width&&(b.right>innerWidth+1)&&getComputedStyle(e).position!=='fixed'&&!e.closest('.hs,.scroller,.wk,[style*=overflow],.xact,.chips')}).slice(0,3).map(e=>e.className+':'+(e.textContent||'').slice(0,30))""")
        if bad:issues.append([r,'offscreen',bad])
        n=pg.locator('#app button:visible').count()
        for i in range(min(n,40)):
            try:
                pg.goto(U+'#'+r) if pg.evaluate('location.hash')!='#'+r else None
                btns=pg.locator('#app button:visible')
                if i>=btns.count():break
                bt=btns.nth(i)
                if bt.evaluate("(e,s)=>e.matches(s)",SKIP):continue
                lab=bt.evaluate("e=>e.outerHTML.slice(0,90)")
                bt.click(timeout=1500);pg.wait_for_timeout(120)
                # if a sheet opened, try its save / primary button, then close
                if pg.locator('#ov.open,#ov[open],.ov.show').count() or pg.locator('[data-rxsave]:visible').count():
                    if pg.locator('[data-rxsave]:visible').count():pg.click('[data-rxsave]:visible');pg.wait_for_timeout(120)
                pg.keyboard.press('Escape');pg.wait_for_timeout(80)
                if len(errs)>e0:issues.append([r,lab,errs[e0:]]);e0=len(errs)
            except Exception as ex:
                pass
            # end any started workout so next click is from a clean state
            if pg.evaluate("!!localStorage.getItem('wm-active')"):
                pg.evaluate("s=>{localStorage.setItem('wm-state',s);localStorage.removeItem('wm-active')}",base);pg.goto(U+'#'+r);pg.reload();pg.wait_for_timeout(200)
    print('ISSUES',json.dumps(issues,indent=0)[:6000])
