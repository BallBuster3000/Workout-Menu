import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
from PIL import Image
import io,sys
U='http://localhost:8765/index.html'
FONT=sys.argv[1] if len(sys.argv)>1 else ''
SEL='.rkn,.cells .dy,.ex .n,.ib,.calb,.x,.stepper button,[data-wst],.tmr button,.sgm,.choice button'
def ink(png):
    im=Image.open(io.BytesIO(png)).convert('RGB');w,h=im.size;px=im.load();bg=px[0,0];xs=[];ys=[]
    for y in range(h):
        for x in range(w):
            r,g,b=px[x,y]
            if abs(r-bg[0])+abs(g-bg[1])+abs(b-bg[2])>120: xs.append(x);ys.append(y)
    if not xs:return None
    return ((min(xs)+max(xs))/2-(w-1)/2)/3,((min(ys)+max(ys))/2-(h-1)/2)/3
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=3)
    pg.goto(U);pg.evaluate('localStorage.clear()');pg.reload();pg.wait_for_timeout(300);finish_onb(pg)
    pg.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.tips={start:1,edit:1,live:1,week:1,sg:1,hist:1};s.goal={main:'muscle'};s.showAll=true;
    const d=n=>{const x=new Date();x.setDate(x.getDate()-n);return x.toISOString().slice(0,10)};s.hist=[1,2,3,5].map(n=>({ts:Date.now()-n*864e5,d:d(n),s:['full','swim','core','mobility'][n%4],dur:2400,eff:3}));localStorage.setItem('wm-state',JSON.stringify(s))}""")
    css="*{transition:none!important;animation:none!important}"+(f"body,button,input{{font-family:'{FONT}'!important}}" if FONT else '')
    worst=[]
    def scan(tag):
        pg.add_style_tag(content=css);pg.wait_for_timeout(150)
        seen=set()
        for e in pg.query_selector_all(SEL):
            try:
                if not e.is_visible():continue
                bb=e.bounding_box()
                if not bb or bb['y']<0 or bb['y']+bb['height']>844 or bb['width']>80:continue
                key=pg.evaluate("e=>e.className+'|'+e.textContent.trim().slice(0,4)",e)
                if key in seen:continue
                seen.add(key)
                pg.evaluate("e=>{e.dataset.sb=e.getAttribute('style')||'';e.style.background='transparent';e.style.boxShadow='none';e.style.border='0';e.style.outline='0'}",e)
                r=ink(e.screenshot())
                pg.evaluate("e=>{e.setAttribute('style',e.dataset.sb)}",e)
                if r: worst.append((max(abs(r[0]),abs(r[1])),tag,key,r))
            except Exception as ex:pass
    for h in ['menu','cal','recs','s-core','settings']:
        pg.goto(U+'#'+h);pg.reload();pg.wait_for_timeout(400);scan(h)
    pg.goto('about:blank');pg.goto(U+'#s-full');pg.wait_for_timeout(500)
    try:
        pg.wait_for_selector('.rxb', timeout=4000); pg.evaluate("document.querySelector('.rxb').click()");pg.wait_for_timeout(400);scan('rxsheet')
    except Exception as ex: print('rx skip',str(ex)[:80], pg.url, pg.inner_text('#app')[:150].replace('\n',' | '), pg.locator('#ov:not([hidden])').count())
    # the builder keeps an unsaved draft open across reloads, so it comes last
    pg.goto('about:blank');pg.goto(U+'#build');pg.wait_for_timeout(300);pg.click('[data-cpopen]');pg.wait_for_timeout(300);pg.locator('[data-cpw]').first.click();pg.wait_for_timeout(400);scan('builder')
    worst.sort(reverse=True)
    print('FONT',FONT or 'default','items',len(worst))
    for w in worst[:14]:print(f"{w[0]:.2f} {w[1]:8} {w[2][:36]:36} dx={w[3][0]:+.2f} dy={w[3][1]:+.2f}")
