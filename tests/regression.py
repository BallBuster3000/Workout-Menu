import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
import json
U='http://localhost:8765/index.html'
issues=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    GAP="() => {\n  const SEL = '.btn, textarea, input.fld2, input.srch, .grp, .seg, .chips, .fig, .cal, select';\n  const roots = [document.querySelector('#ov.on .panel') || document.querySelector('#ov .panel:not([hidden])'), document.getElementById('app')].filter(Boolean);\n  const out = [];\n  for (const root of roots) {\n    if (root.offsetParent === null && root.id !== 'app') continue;\n    const els = [...root.querySelectorAll(SEL)].filter(e => {\n      const r = e.getBoundingClientRect();\n      if (!r.width || !r.height) return false;\n      if (e.closest('.grp') && !e.matches('.grp')) return false;        // rows inside a card touch by design\n      if (e.parentElement.closest(SEL)) return false;                     // nested parts\n      return getComputedStyle(e).visibility !== 'hidden';\n    });\n    const B = els.map(e => ({ e, r: e.getBoundingClientRect() }));\n    for (const a of B) {\n      let best = null;\n      for (const b of B) {\n        if (a === b) continue;\n        const hOver = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);\n        if (hOver < 8 || b.r.top < a.r.bottom - 1) continue;\n        if (!best || b.r.top < best.r.top) best = b;\n      }\n      if (best) {\n        const g = Math.round(best.r.top - a.r.bottom);\n        if (g < 8) out.push(`${g}px: ${(a.e.textContent||a.e.placeholder||a.e.className).trim().slice(0,30)} -> ${(best.e.textContent||best.e.placeholder||best.e.className).trim().slice(0,30)}`);\n      }\n    }\n  }\n  return [...new Set(out)];\n}\n"
    def chk(tag):
        g=pg.evaluate(GAP)
        if g: issues.append((tag,['spacing']+g))
        if errs: issues.append((tag,list(errs)));errs.clear()
    pg.goto(U);pg.evaluate("localStorage.clear()");pg.reload();pg.wait_for_timeout(700)
    pg.screenshot(path='out/r_welcome.png');chk('welcome')
    print('welcome card:',pg.locator('[data-seedyes]').count())
    finish_onb(pg);pg.goto(U+'#data');pg.wait_for_timeout(300);pg.click('[data-seedyes]');pg.goto(U+'#menu');pg.wait_for_timeout(200);pg.wait_for_timeout(400);chk('seed');
    for _s in ('[data-restore]','[data-export]'):
        pg.goto(U+'#data');pg.wait_for_timeout(300);pg.click(_s);pg.wait_for_timeout(400);chk('sheet '+_s);pg.keyboard.press('Escape');pg.wait_for_timeout(250)
    pg.goto(U+'#menu');pg.wait_for_timeout(300)
    # every hash
    ids=pg.evaluate("Object.keys(MENU_IDS=window.__x||{})") if False else None
    hashes=['menu','lib','lib-w','lib-x','lib-x-legs','cal','help','history','guide','cooldown','build','m-strength','m-lower','m-upper','m-restricted','m-corefunc','m-cardio','m-recovery']
    sids=pg.evaluate("""(()=>{const o=[];document.querySelectorAll('a').forEach(()=>{});return null})()""")
    for h in hashes:
        pg.evaluate(f"location.hash='{h}'");pg.wait_for_timeout(120);chk('view '+h)
    # a subtitle or note must never touch the card under it (Preferences had 0px)
    SUBGAP="()=>[...document.querySelectorAll('#app p.sub+.grp,#app p.note+.grp')].map(g=>Math.round(g.getBoundingClientRect().top-g.previousElementSibling.getBoundingClientRect().bottom)).filter(x=>x<8)"
    for h in hashes+['prefs','account','settings','settings-general','settings-workouts','settings-progression','settings-body','body','tips','privacy','howrec','recs','sore','prog']:
        pg.evaluate(f"location.hash='{h}'");pg.wait_for_timeout(120)
        sg=pg.evaluate(SUBGAP)
        if sg: issues.append((f'subtitle touches the card below on {h}',sg))
    pg.evaluate("location.hash='prefs'");pg.wait_for_timeout(150)
    if pg.locator('#app h1.lt+.phd').count()!=1 or pg.locator('#app .phd~.grp').count()<4: issues.append(('Preferences: title, profile header and grouped sections not found in order',))
    # every session id via menu links
    allS=set()
    for h in hashes:
        pg.evaluate(f"location.hash='{h}'");pg.wait_for_timeout(100)
        for a in pg.eval_on_selector_all('a[href^="#s-"]','e=>e.map(x=>x.getAttribute("href"))'):allS.add(a[1:])
    print('sessions reachable',len(allS))
    for sid in sorted(allS):
        pg.evaluate(f"location.hash='{sid}'");pg.wait_for_timeout(100);chk('session '+sid)
        # open every exercise sheet
        n=pg.locator('#app .nm').count()
        for i in range(n):
            pg.locator('#app .nm').nth(i).click();pg.wait_for_timeout(40);chk(f'sheet {sid} {i}')
            if pg.locator('#ov').is_hidden(): issues.append(('sheet not open',sid,i))
            pg.evaluate("document.querySelector('[data-close]')&&document.querySelector('[data-close]').click()")
    # library sheets
    n=0
    for a in pg.evaluate("AREAS.map(a=>a.toLowerCase()).concat(['other'])"):
        pg.evaluate("a=>{location.hash='lib-x-'+a}",a);pg.wait_for_timeout(150)
        m=pg.locator('#app [data-ex]').count();n+=m
        for i in range(m):
            pg.locator('#app [data-ex]').nth(i).click();pg.wait_for_timeout(30)
            pg.evaluate("document.querySelector('[data-close]').click()")
    print('library items',n)
    chk('library sheets')
    # history entries render
    ts=pg.evaluate("JSON.parse(localStorage.getItem('wm-state')).hist.map(e=>e.ts)")
    for t in ts[:80]:
        pg.evaluate(f"location.hash='h-{t}'");pg.wait_for_timeout(25)
    chk('history entries')
    # calendar months back
    pg.evaluate("location.hash='cal'");pg.wait_for_timeout(200)
    for i in range(5):
        pg.click('[data-cm="-1"]');pg.wait_for_timeout(100)
        for j in range(pg.locator('.dy.w').count()):
            pg.locator('.dy.w').nth(j).click();pg.wait_for_timeout(20);pg.evaluate("document.querySelector('[data-close]').click()")
    chk('calendar')
    # workout flow with comma decimal and per hand
    pg.evaluate("location.hash='s-upper-bench'");pg.wait_for_timeout(200);pg.click('#start');pg.wait_for_timeout(200)
    pg.click('.rxw[data-rxe="dbbench"]');pg.wait_for_timeout(200);pg.fill('#wv0','27,5');pg.click('[data-rxsave]');pg.wait_for_timeout(200)
    print('comma stored kg:',pg.evaluate("JSON.parse(localStorage.getItem('wm-active')).v.dbbench"))
    # lock: try tabs/hash
    pg.evaluate("location.hash='cal'");pg.wait_for_timeout(200);print('lock ->',pg.evaluate('location.hash'),'tabs hidden',pg.evaluate("document.getElementById('tabs').hidden"))
    # reload keeps
    pg.reload();pg.wait_for_timeout(500);print('after reload value',pg.inner_text('.rxw[data-rxe="dbbench"]'))
    # lb toggle
    pg.click('[data-u="lb"]');pg.wait_for_timeout(200);print('lb shown',pg.inner_text('.rxw[data-rxe="dbbench"]'));pg.click('[data-u="kg"]');pg.wait_for_timeout(200)
    pg.click('#finish');pg.click('[data-finv="1"]');pg.wait_for_timeout(600);chk('finish')
    st=pg.evaluate("JSON.parse(localStorage.getItem('wm-state'))")
    print('last dbbench',st['last'].get('dbbench'),st['lastm'].get('dbbench'))
    pg.screenshot(path='out/r_done.png')
    # cool-down only day shouldn't mark complete: tested logically below
    # delete history entry & tombstone
    t=st['hist'][-1]['ts'];pg.evaluate(f"location.hash='h-{t}'");pg.wait_for_timeout(200);pg.click('button.rd[data-del]');pg.wait_for_timeout(200);pg.click('[data-delok]');pg.wait_for_timeout(300)
    st=pg.evaluate("JSON.parse(localStorage.getItem('wm-state'))");print('gone has',t in st['gone'])
    # custom workout create, log, delete, then calendar day
    pg.evaluate("location.hash='m-upper'");pg.wait_for_timeout(200);pg.click('[data-newin]');pg.wait_for_timeout(200)
    pg.click('[data-pick]');pg.wait_for_timeout(200);pg.click('[data-pk="pushup"]');pg.click('[data-pkadd]');pg.wait_for_timeout(200)
    pg.click('#dsave');pg.wait_for_timeout(300);sid=pg.evaluate('location.hash')[1:];print('custom',sid)
    pg.click('#start');pg.wait_for_timeout(100);pg.click('#finish');pg.click('[data-finv="1"]');pg.wait_for_timeout(300)
    pg.evaluate(f"location.hash='{sid}'");pg.wait_for_timeout(200);pg.click('[data-delw]');pg.wait_for_timeout(100);pg.click('[data-delwok]');pg.wait_for_timeout(300)
    pg.evaluate("location.hash='cal'");pg.wait_for_timeout(200);pg.click('.dy.today');pg.wait_for_timeout(200);chk('cal after custom delete')
    pg.evaluate("location.hash='help'");pg.wait_for_timeout(200);pg.evaluate("location.hash='history'");pg.wait_for_timeout(200);chk('history after custom delete')
    print('history rows today',pg.locator('#app a[href^="#h-"]').count())
    # timer full run quickly
    pg.evaluate("location.hash='s-full'");pg.wait_for_timeout(200)
    pg.click('[data-tm="plank"]');pg.wait_for_timeout(150);chk('start confirm from play');pg.click('[data-tmgo]');pg.wait_for_timeout(300);pg.click('.tmmx');pg.wait_for_timeout(100)
    for i in range(6):
        if pg.locator('[data-tmskip]:visible').count(): pg.click('[data-tmskip]');pg.wait_for_timeout(60)
    print('timer phase',pg.evaluate("document.getElementById('tm').dataset.p"));pg.click('[data-tmpp]');chk('timer')
    pg.evaluate('tmClose()');pg.click('#cancel');pg.click('[data-cancelok]');pg.wait_for_timeout(300)  # the timer now starts the workout, so end it
    # dark mode
    pg.emulate_media(color_scheme='dark');pg.evaluate("location.hash='menu'");pg.wait_for_timeout(300);pg.screenshot(path='out/r_dark1.png')
    pg.evaluate("location.hash='s-full'");pg.wait_for_timeout(300);pg.locator('#app .nm').first.click();pg.wait_for_timeout(300);pg.screenshot(path='out/r_dark2.png')
    pg.evaluate("document.querySelector('[data-close]').click()");pg.evaluate("location.hash='cal'");pg.wait_for_timeout(300);pg.screenshot(path='out/r_dark3.png')
    # small phone
    pg.emulate_media(color_scheme='light');pg.set_viewport_size({'width':320,'height':640});pg.evaluate("location.hash='s-upper-bench'");pg.wait_for_timeout(200);pg.click('#start');pg.wait_for_timeout(200);pg.screenshot(path='out/r_small.png')
    ov=pg.evaluate("document.documentElement.scrollWidth");print('scrollWidth at 320:',ov)
    pg.click('#cancel');pg.click('[data-cancelok]')
    # --- visual design pass: contrast tokens, tap areas, desktop layout ---
    CT="""()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=[m[0],m[1],m[2]].map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};
      const col=v=>{const e=document.createElement('i');e.style.color='var(--'+v+')';document.body.appendChild(e);const c=getComputedStyle(e).color;e.remove();return c};
      const cr=(a,b)=>{const x=L(col(a)),y=L(col(b));return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
      const out=[];for(const [a,b] of [['alt','grp'],['alt','bg'],['alt','alt-1'],['alt','hover'],['alt','press'],['acc','grp'],['acc','bg'],['acc','acc-1'],['mute','grp'],['mute','bg'],['on-alt','alt'],['on-acc','acc'],['ink','acc-3']]){const r=cr(a,b);if(r<4.5)out.push(a+' on '+b+' '+r.toFixed(2))}return out}"""
    for scheme in ('light','dark'):
        pg.emulate_media(color_scheme=scheme)
        low=pg.evaluate(CT)
        if low: issues.append(('contrast '+scheme,low))
    pg.emulate_media(color_scheme='light');pg.set_viewport_size({'width':390,'height':844})
    HIT="""(sel)=>{const bad=[];let n=0;document.querySelectorAll(sel).forEach(e=>{e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect();if(!r.width||!r.height||(r.width<2&&r.height<2)||getComputedStyle(e).visibility==='hidden')return;n++;const cx=r.left+r.width/2,cy=r.top+r.height/2;const pts=[[cx,cy-21],[cx,cy+21]];for(const [x,y] of pts){if(x<0||y<0||x>innerWidth||y>innerHeight)continue;const h=document.elementFromPoint(x,y);if(!(h&&(h===e||e.contains(h)||h.closest('button,a')===e)))bad.push(sel+' '+(e.textContent||e.className).trim().slice(0,20))}});return {n,bad}}"""
    tapn=0
    for hh,sels in (('menu',['.lnk','.shb .lnk','.tip1 .lnk']),('s-full',['.tmb','.ib','.x']),('settings-progression',['.stepper.sm button']),('cal',['.calb'])):
        pg.evaluate(f"location.hash='{hh}'");pg.wait_for_timeout(300)
        for sel in sels:
            r=pg.evaluate(HIT,sel);tapn+=r['n']
            if r['bad']: issues.append(('tap area 44',r['bad'][:4]))
    pg.evaluate("location.hash='s-full'");pg.wait_for_timeout(200);pg.click('#app .nm');pg.wait_for_timeout(300)
    r=pg.evaluate(HIT,'.x');tapn+=r['n']
    if r['bad']: issues.append(('tap area 44 (.x)',r['bad'][:4]))
    pg.keyboard.press('Escape');pg.wait_for_timeout(200)
    print('tap areas checked',tapn)
    if tapn<5: issues.append(('tap area test found too few controls',tapn))
    # desktop: sidebar selected item, full-screen timer and toast beside the sidebar
    pg.set_viewport_size({'width':1280,'height':800});pg.evaluate("location.hash='menu'");pg.wait_for_timeout(400)
    sb=pg.evaluate("""(()=>{const a=document.querySelector('.tabs a.on');const t=document.createElement('i');t.style.color='var(--acc)';document.body.appendChild(t);const acc=getComputedStyle(t).color;t.style.color='var(--on-acc)';const oa=getComputedStyle(t).color;t.remove();const s=getComputedStyle(a);return [s.backgroundColor===acc,s.color===oa]})()""")
    if sb!=[True,True]: issues.append(('desktop sidebar selected item is accent fill with on-accent text',sb))
    pg.evaluate("location.hash='s-full'");pg.wait_for_timeout(300);pg.click('[data-tm="plank"]');pg.wait_for_timeout(200);pg.click('[data-tmgo]');pg.wait_for_timeout(300)
    pg.evaluate("undoToast('Check position')");pg.wait_for_timeout(500)
    g=pg.evaluate("""(()=>{const t=document.getElementById('toast').getBoundingClientRect(),m=document.querySelector('.tmm').getBoundingClientRect(),rail=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--rail'));return {gap:m.top-t.bottom,cx:(t.left+t.right)/2,want:rail+(innerWidth-rail)/2,tmGap:null}})()""")
    if not(g['gap']>=7.5 and g['gap']<=8.5): issues.append(('toast sits 8px above mini timer',g))
    if abs(g['cx']-g['want'])>1.5: issues.append(('toast centred on content column',g))
    pg.click('.tmmx');pg.wait_for_timeout(300)
    tl=pg.evaluate("document.getElementById('tm').getBoundingClientRect().left")
    if abs(tl-248)>1: issues.append(('full-screen timer starts at the sidebar edge',tl))
    pg.click('[data-tmpp]');pg.set_viewport_size({'width':390,'height':844})
    # sheet action buttons stay reachable at every screen size (DESIGN.md 4l): inside the viewport, not covered, no scrolling needed
    BTN="""()=>{const p=document.querySelector('#ov:not([hidden]) .panel');if(!p)return null;const vw=innerWidth,vh=innerHeight,q='.sheetb .btn,.onbn .btn,.confirm .btn',bad=[];
      const all=[...p.querySelectorAll(q)].filter(b=>b.getBoundingClientRect().width>0);
      all.forEach(b=>{const r=b.getBoundingClientRect(),c=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);
        if(!(r.top>=-0.5&&r.bottom<=vh+0.5&&r.left>=-0.5&&r.right<=vw+0.5&&c&&(c===b||b.contains(c))))bad.push({t:b.textContent.trim().slice(0,24),top:Math.round(r.top),bottom:Math.round(r.bottom),vh,hit:c&&c.className})});
      return{n:all.length,bad}}"""
    VPS=[(320,568),(375,667),(393,852),(430,932),(844,390),(768,1024),(1440,900)]
    ENTRIES=[('data','[data-export]'),('data','[data-restore]'),('data','[data-reset]'),('menu','[data-more]'),('account','[data-fb]'),('body','[data-bopen]'),('menu','[data-sg]'),('menu','[data-sore]'),
             ('s-full','.nm'),('s-full','[data-tm]'),('lib','[data-newex]'),('cal','.dy.w'),('settings','[data-goal]'),('guide','[data-goal]'),('menu','[data-goal]'),('menu','[data-addw]')]
    for (vw,vh) in VPS:
        ctx=b.new_context(viewport={'width':vw,'height':vh});q=ctx.new_page();qe=[];q.on('pageerror',lambda e:qe.append(str(e)))
        def btn_check(tag):
            q.wait_for_timeout(400);r=q.evaluate(BTN)
            if r is None: issues.append((f'{tag} {vw}x{vh}: no sheet open'));return 0
            if r['bad']: issues.append((f'{tag} {vw}x{vh}: action buttons not reachable',r['bad']))
            return r['n']
        q.goto(U);q.evaluate("localStorage.clear()");q.reload();q.wait_for_timeout(600)
        if q.locator('#ov:not([hidden]) .onbn.wcb').count():  # the first screen: sign in or skip
            if not btn_check('first screen'): issues.append((f'first screen {vw}x{vh}: no action buttons'))
            q.click('#ov .panel .onbn.wcb [data-ob="1"]');q.wait_for_timeout(150)
        for i in range(10):  # onboarding questions
            if not btn_check(f'onboarding question {i+1}'): issues.append((f'onboarding question {i+1} {vw}x{vh}: no action buttons'))
            if q.locator('#ov .panel [data-oa]').count():q.click('#ov .panel [data-oa]')
            q.wait_for_timeout(80);q.click('#ov .panel [data-ob="1"]');q.wait_for_timeout(150)
        q.wait_for_timeout(400)
        q.goto(U+'#data');q.wait_for_timeout(300);q.click('[data-seedyes]');q.wait_for_timeout(500)
        opened=0
        for h,sel in ENTRIES:
            q.goto(U+'#'+h);q.wait_for_timeout(250)
            if q.locator(sel).count()==0: continue
            q.locator(sel).first.click();q.wait_for_timeout(100)
            if q.locator('#ov:not([hidden])').count()==0: continue
            n=btn_check(f'sheet {h} {sel}');opened+=1
            q.keyboard.press('Escape');q.wait_for_timeout(250)
            if q.locator('#ov:not([hidden]) .confirm').count(): q.evaluate("document.querySelector('#ov .confirm [data-close],#ov [data-close]').click()");q.wait_for_timeout(200)
        if opened<7: issues.append((f'{vw}x{vh}: only {opened} sheets could be opened for the button check',))
        if qe: issues.append((f'{vw}x{vh} page errors',qe[:3]))
        print('buttons reachable',vw,vh,'sheets',opened);ctx.close()
    print('ISSUES',json.dumps(issues,indent=0)[:3000])
