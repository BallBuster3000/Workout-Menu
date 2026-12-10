"""Persona walk-through. Each persona answers the first questions the way that person would, then visits every
main page and Settings page at 320 (light) and 390 (dark), opens today's pick, does it and comes back to Workouts.
Every page is checked for what DESIGN.md rules out and a layout audit cannot see: leaked values (undefined, NaN),
"sec" instead of seconds, ranges, exclamation marks, controls with no name, sideways scrolling, clipped or
off-screen text and script errors. Screenshots go to out/personas/. Run from tests/ with the server on 8765."""
import os, sys, json
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/index.html'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'personas'); os.makedirs(OUT, exist_ok=True)

PERSONAS = {
    # 68, new to exercise, arthritis and weak bones, no equipment, 10 minutes, 2 days, pounds
    'maria': dict(goals=['move', 'health'], level='new', equips=['none'], limits=['knees', 'joints'], cond=['arthritis', 'bone'], time='10', days='2', name='Maria', age='68', sex='f', unit='lb', meno='no'),
    # 25, trains regularly, gym and dumbbells, strength and lean, 6 days
    'jake': dict(goals=['strength', 'lean'], level='fit', equips=['gym', 'db'], limits=['none'], cond=['none'], time='45', days='6', name='Jake', age='25', sex='m', unit='kg'),
    # 47, perimenopause, dumbbells at home, careful with her back, 3 days
    'priya': dict(goals=['fit', 'strength'], level='some', equips=['db'], limits=['back'], cond=['none'], time='25', days='3', name='Priya', age='47', sex='f', unit='kg', meno='peri'),
    # no name or age, gender other, heart condition, wants to lose weight
    'sam': dict(goals=['lose'], level='some', equips=['none'], limits=['none'], cond=['heart'], time='25', days='4', name='', age='', sex='x', unit='kg'),
    # leaves most things at the default, a long name, the oldest allowed age, 1 day a week
    'lee': dict(goals=['health'], level='new', equips=['gym'], limits=['none'], cond=['none'], time='45', days='1', name='Alexandra-Catherine', age='99', sex=None, unit=None),
}
PAGES = ['', 'menu', 'prog', 'lib', 'cal', 'account', 'settings', 'settings-general', 'settings-workouts', 'settings-progression',
         'settings-body', 'settings-suggestions', 'prefs', 'body', 'history', 'howrec', 'privacy', 'sore', 'recs']
QKEY = [('goals', 'What do you want'), ('level', 'How active'), ('equips', 'What can you use'), ('limits', 'careful with'),
        ('cond', 'health conditions'), ('time', 'How long'), ('days', 'How many days'), ('meno', 'menopause')]

CHECK_JS = r"""async () => {
 await Promise.all(document.getAnimations().filter(a=>a.effect&&a.effect.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>0)));
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 const out=[], W=innerWidth, txt=document.body.innerText, flat=txt.replace(/\n/g,' ');
 const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&!e.closest('[hidden],[inert]')};
 if (document.scrollingElement.scrollWidth>W+1) out.push('page scrolls sideways');
 for (const re of [/\bundefined\b/,/\bNaN\b/,/\[object/,/\bnull\b/,/Infinity/,/Invalid Date/]) { const m=flat.match(re); if (m) out.push('leaked value: …'+flat.slice(Math.max(0,m.index-40),m.index+20)) }
 { const m=flat.match(/\S+!(\s|$)/); if (m) out.push('exclamation mark: '+m[0]) }
 { const m=flat.match(/\b\d+ ?[-–] ?\d+ ?(min|reps?|s|sec|seconds|m|kg|lb)\b/); if (m) out.push('range in a value: '+m[0]) }
 { const m=flat.match(/.{0,30}\bsecs?\b.{0,10}/); if (m) out.push('"sec" instead of seconds or s: '+m[0]) }
 const ids={}; document.querySelectorAll('[id]').forEach(e=>ids[e.id]=(ids[e.id]||0)+1); for (const k in ids) if (ids[k]>1) out.push('duplicate id '+k);
 document.querySelectorAll('button,a[href],[role=button],[role=switch],input').forEach(b=>{ if(!vis(b)) return; const lab=b.labels&&b.labels.length?b.labels[0].innerText:''; const n=(b.getAttribute('aria-label')||b.innerText||b.title||b.placeholder||lab||'').trim(); if(!n) out.push('control with no name: '+b.outerHTML.slice(0,80)) });
 document.querySelectorAll('#app *').forEach(e=>{ if(e.children.length||e.closest('.chips,svg')||!vis(e)||!(e.innerText||'').trim()) return; const s=getComputedStyle(e),r=e.getBoundingClientRect();
   if (e.scrollWidth>e.clientWidth+2&&s.overflow!=='visible'&&s.textOverflow!=='ellipsis') out.push('clipped text: '+e.innerText.slice(0,40));
   if (r.right>W+1||r.left<-1) out.push('text off screen: '+e.innerText.slice(0,40)) });
 return [...new Set(out)];
}"""

problems, log = [], []

def answer(pg, p, who):
    for i in range(20):
        if not pg.locator('#ov:not([hidden]) .panel .onbn').count(): return True
        if pg.locator('[data-obdone]').count(): pg.click('[data-obdone]'); pg.wait_for_timeout(300); return True
        if pg.locator('[data-obbody]').count():
            pg.click('[data-obskip]' if pg.locator('[data-obskip]').count() else '[data-obbody]'); pg.wait_for_timeout(200); continue
        t = pg.inner_text('#ov .panel h2')
        if pg.locator('#oname').count():
            if p['name']: pg.fill('#oname', p['name'])
            if p['age']: pg.fill('#oage', p['age'])
            if p['sex']: pg.click(f'[data-og="{p["sex"]}"]')
            if p['unit']: pg.click(f'[data-ou="{p["unit"]}"]')
        else:
            k = next((k for k, s in QKEY if s in t), None); v = p.get(k)
            for x in (v if isinstance(v, list) else [v] if v else []):
                if pg.locator(f'.panel [data-oa="{x}"]').count(): pg.click(f'.panel [data-oa="{x}"]')
            if not pg.locator('.panel [data-oa][aria-pressed=true], .panel [data-oa][aria-checked=true]').count() and pg.locator('.panel [data-oa]').count():
                pg.click('.panel [data-oa]')
        pg.click('.panel [data-ob="1"]'); pg.wait_for_timeout(150)
    problems.append(f'{who}: the first questions did not finish'); return False

def check(pg, tag):
    for i in pg.evaluate(CHECK_JS): problems.append(f'{tag}: {i}')
    pg.screenshot(path=os.path.join(OUT, tag.replace(' ', '_').replace('/', '') + '.png'), full_page=True)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--no-sandbox'])
    for who, p in PERSONAS.items():
        for w, scheme in [(320, 'light'), (390, 'dark')]:
            ctx = br.new_context(viewport={'width': w, 'height': 700}, color_scheme=scheme, has_touch=True, is_mobile=True)
            pg = ctx.new_page(); tag0 = f'{who} {w}'
            pg.on('pageerror', lambda e, t=tag0: problems.append(f'{t}: script error {str(e)[:200]}'))
            pg.on('console', lambda m, t=tag0: m.type == 'error' and problems.append(f'{t}: console error {m.text[:200]}'))
            pg.goto(U); pg.wait_for_timeout(500)
            if not answer(pg, p, tag0): ctx.close(); continue
            for h in PAGES:
                pg.evaluate('h=>location.hash=h', h); pg.wait_for_timeout(200); check(pg, f'{tag0} {h or "home"}')
            pg.evaluate("location.hash=''"); pg.wait_for_timeout(250)
            hero = pg.locator('.hero a[href^="#s-"]').first
            if not hero.count(): problems.append(f'{tag0}: no workout suggested for today'); ctx.close(); continue
            hero.click(); pg.wait_for_timeout(300); sid = pg.evaluate('location.hash'); log.append(f'{tag0}: today\'s pick {sid}')
            check(pg, f'{tag0} pick')
            pg.click('#start'); pg.wait_for_timeout(250); check(pg, f'{tag0} live')
            pg.click('#finish'); pg.wait_for_timeout(250)
            if pg.locator('[data-finv="1"]').count(): pg.click('[data-finv="1"]'); pg.wait_for_timeout(400)
            pg.evaluate("location.hash=''"); pg.wait_for_timeout(300); check(pg, f'{tag0} done')
            if 'Take an easy week' in pg.inner_text('#app'): problems.append(f'{tag0}: an easy week is offered after the first workout')
            st = pg.evaluate("JSON.parse(localStorage.getItem('wm-state'))")
            if not (st.get('hist') or []): problems.append(f'{tag0}: the finished workout was not saved')
            ctx.close()
    br.close()

print('\n'.join(log))
for x in problems: print('FAIL', x)
print('RESULT', 'FAILED' if problems else 'ALL PASSED', f'({len(PERSONAS)} personas, 2 sizes, {len(PAGES) + 3} screens each)')
sys.exit(1 if problems else 0)
