import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
U='http://localhost:8765/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2);pg=ctx.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(U);pg.evaluate('localStorage.clear()');pg.reload();pg.wait_for_timeout(300);finish_onb(pg)
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.tips={start:1};localStorage.setItem('wm-state',JSON.stringify(s))}")
    pg.goto('about:blank');pg.goto(U+'#s-full');pg.wait_for_timeout(500)
    names=lambda:pg.eval_on_selector_all('.gex .edr .nm span','e=>e.map(x=>x.textContent)')
    print('rows',names())
    pg.screenshot(path='out/ge0.png')
    cdp=ctx.new_cdp_session(pg)
    def T(t,x=0,y=0):cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    r=pg.locator('.gex .edr').nth(1).bounding_box();y=r['y']+r['height']/2
    # swipe left
    T('touchStart',330,y)
    for k in range(1,11):T('touchMove',330-15*k,y);pg.wait_for_timeout(16)
    T('touchEnd');pg.wait_for_timeout(400);pg.screenshot(path='out/ge1.png');print('open:',pg.locator('.edr.xo').count())
    n0=names()[:3];pg.locator('.edr.xo .xdl').click();pg.wait_for_timeout(300);print('confirm shown:',pg.locator('.confirm').count());pg.click('[data-rmvok]');pg.wait_for_timeout(400);print('before',n0,'after delete',names()[:3]);pg.screenshot(path='out/ge2.png')
    # long press drag row 0 down 2 rows
    r=pg.locator('.gex .edr').nth(0).bounding_box();y=r['y']+r['height']/2
    T('touchStart',200,y);pg.wait_for_timeout(600)
    for k in range(1,16):T('touchMove',200,y+10*k);pg.wait_for_timeout(30)
    pg.screenshot(path='out/ge3.png');T('touchEnd');pg.wait_for_timeout(500);print('after drag',names()[:4])
    # tap name opens sheet
    pg.locator('.gex .edr .nm').nth(0).tap();pg.wait_for_timeout(400);print('sheet open:',not pg.evaluate("document.getElementById('ov').hidden"));pg.evaluate("document.querySelector('[data-close]').click()");pg.wait_for_timeout(300)
    # vertical scroll gesture should not trigger anything
    pg.locator('.xadd').click();pg.wait_for_timeout(400);print('picker open:',pg.inner_text('#ovt'))
    pg.locator('#panel [data-pk], #panel .pkr, #panel button.r').first.click();pg.wait_for_timeout(200)
    btn=pg.locator('#panel .sheetb .btn, #panel [data-pkadd], #panel [data-pkok]')
    print('picker buttons',btn.count());
    if btn.count():btn.first.click();pg.wait_for_timeout(400)
    print('after add', len(names()), names()[-2:]);pg.screenshot(path='out/ge4.png',full_page=True)
    print('state sov', bool(pg.evaluate("JSON.parse(localStorage.getItem('wm-state')).sov.full")))
    # active workout: no gestures
    pg.click('#start');pg.wait_for_timeout(300);print('gex during workout',pg.locator('.gex').count())
