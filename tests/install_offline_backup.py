import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
import json
U='http://localhost:8765/'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);ctx=b.new_context(**p.devices['iPhone 13'],accept_downloads=True);pg=ctx.new_page();pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(U);pg.wait_for_timeout(800)
    # wait for the worker to activate (up to 15 s): under load, as when the gate runs scripts in parallel, it takes longer than 0.8 s
    print('sw',pg.evaluate("Promise.race([navigator.serviceWorker.ready.then(r=>!!r.active),new Promise(r=>setTimeout(()=>r(false),15000))])"))
    m=pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json())");print('manifest ok',m['short_name'],len(m['icons']))
    finish_onb(pg);pg.wait_for_timeout(300)
    # seed 6 workouts 40 days ago
    pg.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.tips={start:1,edit:1,live:1,week:1,sg:1,hist:1};const d=n=>{const x=new Date();x.setDate(x.getDate()-n);return x.toISOString().slice(0,10)};s.hist=[40,38,35,33,30,20].map(n=>({ts:Date.now()-n*864e5,d:d(n),s:'full',dur:2000}));localStorage.setItem('wm-state',JSON.stringify(s))}""")
    pg.reload();pg.wait_for_timeout(600)
    print('backup card',pg.locator('[data-bknag]').count())
    # offline
    ctx.set_offline(True);pg.reload();pg.wait_for_timeout(800);print('offline title',pg.inner_text('h1.lt'));ctx.set_offline(False)
    # backup
    pg.goto(U+'#data');pg.wait_for_timeout(400);pg.tap('[data-export]');pg.wait_for_timeout(300)
    txt=pg.evaluate("JSON.stringify({app:'workout-menu',format:1,exported:new Date().toISOString(),state:JSON.parse(localStorage.getItem('wm-state'))})");o=json.loads(txt);print('backup keys',o['app'],o['format'],len(o['state']['hist']))
    with pg.expect_download() as dl:
        pg.tap('[data-dl]')
    print('download',dl.value.suggested_filename);pg.wait_for_timeout(400)
    print('backupAt set',pg.evaluate("!!JSON.parse(localStorage.getItem('wm-state')).backupAt"))
    pg.keyboard.press('Escape');pg.wait_for_timeout(200)
    # wipe some data then restore
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.hist=[];localStorage.setItem('wm-state',JSON.stringify(s))}");pg.reload();pg.wait_for_timeout(500)
    pg.goto(U+'#data');pg.wait_for_timeout(300);pg.tap('[data-restore]');pg.wait_for_timeout(300)
    open('out/bk.json','w').write(txt)
    pg.set_input_files('#rsf','out/bk.json');pg.wait_for_timeout(400)
    print('confirm',pg.inner_text('.confirm h2'),'|',pg.inner_text('.confirm p')[:80])
    pg.tap('[data-rsok]');pg.wait_for_timeout(1500)
    print('restored hist',pg.evaluate("JSON.parse(localStorage.getItem('wm-state')).hist.length"))
    # bad file
    pg.goto(U+'#data');pg.wait_for_timeout(300);pg.tap('[data-restore]');pg.wait_for_timeout(300);pg.fill('#rst','{"x":1}');pg.tap('[data-rspaste]');pg.wait_for_timeout(200);print('bad msg',pg.inner_text('#rsm'))
    pg.keyboard.press('Escape')
    pg.goto(U+'#privacy');pg.wait_for_timeout(400);print(pg.inner_text('#app')[:200].replace('\n',' | '));pg.screenshot(path='out/priv.png',full_page=True)
    pg.goto(U+'#account');pg.wait_for_timeout(400);pg.screenshot(path='out/acct.png',full_page=True)
