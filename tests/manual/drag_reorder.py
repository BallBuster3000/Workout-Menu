import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
U='http://localhost:8765/index.html'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,device_scale_factor=2);pg=ctx.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(U);pg.evaluate('localStorage.clear()');pg.reload();pg.wait_for_timeout(300);finish_onb(pg)
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.tips={start:1,edit:1};localStorage.setItem('wm-state',JSON.stringify(s))}")
    cdp=ctx.new_cdp_session(pg)
    def T(t,x=0,y=0):cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
    def names():return pg.evaluate("[...document.querySelectorAll('.gex [data-ei]')].map(e=>(e.classList.contains('ind')?'  ':'')+e.querySelector('.nm span').textContent)")
    def drag(idx,dy,dx=0,shot=None):
        r=pg.locator('.gex [data-ei]').nth(idx).bounding_box();x=200;y=r['y']+r['height']/2
        T('touchStart',x,y);pg.wait_for_timeout(450)
        n=20
        for k in range(1,n+1):T('touchMove',x+dx*k/n,y+dy*k/n);pg.wait_for_timeout(25)
        if shot:pg.screenshot(path=shot)
        T('touchEnd');pg.wait_for_timeout(600)
    pg.goto('about:blank');pg.goto(U+'#s-full');pg.wait_for_timeout(500)
    print(names()[:5])
    drag(0,230,shot='out/dg_mid.png');print('down 2:',names()[:5])
    drag(2,-230);print('back up:',names()[:5])
    pg.goto('about:blank');pg.goto(U+'#s-lower-glute');pg.wait_for_timeout(500)
    pg.evaluate("scrollTo(0,300)");pg.wait_for_timeout(200)
    print(names())
    # move Calf Raises (idx4) to end, sliding right to join group
    drag(4,260,60,shot='out/dg_grp.png');print('into group:',names())
    # drag last item up out of group to top
    drag(len(names())-1,-500);print('out to top area:',names())
