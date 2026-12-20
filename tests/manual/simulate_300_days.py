"""300-day usage simulation for Workout Menu.
usage: python3 simulate_300_days.py <persona> <out.json>
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb, skip_wc
import os; os.makedirs('out', exist_ok=True)
import datetime, json, random, sys, time, re
from playwright.sync_api import sync_playwright

U = 'http://localhost:8765/index.html'
PERSONA = sys.argv[1]
OUT = sys.argv[2]
DAYS = int(sys.argv[3]) if len(sys.argv) > 3 else 300
rng = random.Random({'steady': 1, 'double': 2, 'lapsed': 3, 'chaos': 4, 'antoine': 5, 'grandma': 6}.get(PERSONA, 9))
START = datetime.datetime(2026, 1, 5)  # a Monday
BAD = re.compile(r'\bundefined\b|\bNaN\b|\bnull\b|\[object|Invalid Date|Infinity')

log = {'persona': PERSONA, 'days': [], 'findings': [], 'perf': [], 'storage': []}


def finding(day, kind, msg, **kw):
    log['findings'].append(dict(day=day, kind=kind, msg=msg, **kw))


def plan_for(d):
    """returns dict of what the persona does on day index d"""
    wd = (START + datetime.timedelta(days=d)).weekday()
    act = dict(sessions=0, hour=18, sore=None, weigh=False, checkin=None, follow=True, effort=1,
               abandon=False, extra=[])
    if PERSONA == 'steady':
        act['hour'] = rng.choice([7, 7, 12, 18, 18, 19])
        act['sessions'] = 1 if wd in (0, 1, 3, 4, 5) and rng.random() < .9 else 0
        act['effort'] = rng.choice([0, 1, 1, 1, 2])
        if rng.random() < .08: act['sore'] = (rng.choice(['elbow', 'knee', 'lowback', 'shoulder']), rng.choice([0, 1]))
        act['checkin'] = rng.choice(['ok', 'ok', 'same', None])
        act['weigh'] = True
    elif PERSONA == 'double':
        act['hour'] = 7
        act['sessions'] = rng.choice([1, 2, 2, 2, 0, 1]) if wd != 6 else 0
        act['effort'] = rng.choice([1, 2, 2])
        if rng.random() < .15: act['sore'] = (rng.choice(['elbow', 'knee', 'shoulder', 'hip']), rng.choice([0, 1, 2]))
        act['checkin'] = rng.choice(['ok', 'same', None, None])
        act['follow'] = rng.random() < .6
        act['weigh'] = rng.random() < .5
    elif PERSONA == 'lapsed':
        gaps = [(30, 52), (95, 160), (200, 214), (260, 300)]
        off = any(a <= d < b for a, b in gaps)
        act['sessions'] = 0 if off else (1 if rng.random() < .6 else 0)
        act['hour'] = rng.choice([6, 13, 21, 22])
        act['abandon'] = (d + 1) in [a for a, b in gaps]  # start a workout and leave it open before a gap
        act['effort'] = rng.choice([0, 1, 2])
        act['checkin'] = None
        if rng.random() < .1 and not off: act['sore'] = ('lowback', 1)
        act['weigh'] = not off and rng.random() < .3
    elif PERSONA == 'antoine':
        # 5-6 sessions a week by feel, 1-2 cardio days, sometimes core + cardio on one day
        act['hour'] = rng.choice([7, 18, 18, 19])
        act['sessions'] = 0 if (wd == 6 or (wd == 2 and rng.random() < .4)) else 1
        if act['sessions'] and rng.random() < .2: act['sessions'] = 2
        act['effort'] = rng.choice([1, 1, 2, 2, 1])
        if rng.random() < .07: act['sore'] = (rng.choice(['knee', 'hip', 'lowback', 'ankle']), rng.choice([0, 1]))
        act['checkin'] = rng.choice(['ok', 'ok', 'same'])
        act['weigh'] = True
        act['follow'] = 'feel'
        act['cardio_day'] = wd in (2, 5)
    elif PERSONA == 'grandma':
        # 65, two or three easy sessions a week in the morning, follows the app
        act['hour'] = rng.choice([9, 9, 10])
        act['sessions'] = 1 if wd in (0, 2, 4) and rng.random() < .8 else 0
        act['effort'] = rng.choice([0, 0, 0, 1])
        if rng.random() < .1: act['sore'] = (rng.choice(['knee', 'lowback', 'shoulder']), rng.choice([0, 0, 1]))
        act['checkin'] = rng.choice(['ok', 'ok', 'same'])
        act['weigh'] = True
        act['follow'] = True
        act['noweights'] = True
    elif PERSONA == 'chaos':
        act['hour'] = rng.choice([0, 5, 11, 23, 23, 15])
        act['sessions'] = rng.choice([0, 1, 1, 2, 3])
        act['effort'] = rng.choice([0, 1, 2, None])
        if rng.random() < .3: act['sore'] = (rng.choice(['elbow', 'knee', 'lowback', 'shoulder', 'hip', 'neck', 'ankle', 'wrist']), rng.choice([0, 1, 2]))
        act['checkin'] = rng.choice(['ok', 'same', 'upd', None])
        act['follow'] = rng.random() < .3
        act['weigh'] = rng.random() < .2
        act['extra'] = [x for x in ['unit', 'never', 'nottoday', 'histedit', 'plan', 'target', 'calday', 'delete', 'restday', 'clock']
                        if rng.random() < .07]
    return act


with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844})
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:300]))
    pg.on('console', lambda m: m.type == 'error' and 'ERR_' not in m.text and errs.append('console: ' + m.text[:300]))
    pg.clock.install(time=START.replace(hour=8))
    pg.goto(U)
    pg.evaluate('localStorage.clear()')
    pg.goto(U)
    pg.wait_for_timeout(300)
    # onboarding: answer it for steady, skip for others
    try:
        # option keys per question: goals, level, equipment, careful with, health conditions, time, days a week; then About you
        ANS = {'steady': [['strength'], ['new'], ['gym'], ['knees'], ['none'], ['10'], ['3']], 'antoine': [['strength'], ['fit'], ['gym'], ['none'], ['none'], ['45'], ['5']], 'grandma': [['fit'], ['new'], ['none'], ['knees', 'back'], ['arthritis'], ['25'], ['3']]}
        AGE = {'steady': '35', 'antoine': '30', 'grandma': '72'}
        BODY = {'steady': ('180', '80'), 'antoine': ('193', '93'), 'grandma': ('163', '71')}
        skip_wc(pg)
        if PERSONA in ANS:
            for keys in [['cat']] + ANS[PERSONA]:  # the icon comes first
                for k in keys:
                    pg.click('#panel [data-oa="%s"]' % k); pg.wait_for_timeout(30)
                pg.click('#panel [data-ob="1"]'); pg.wait_for_timeout(80)
            pg.fill('#oage', AGE[PERSONA]); pg.click('#panel [data-ob="1"]'); pg.wait_for_timeout(80)
            h, w = BODY[PERSONA]
            if pg.locator('#bh').count(): pg.fill('#bh', h)
            pg.fill('#bw', w)
            if pg.locator('[data-obask]').count() and pg.locator('[data-obask]').first.get_attribute('aria-checked') != 'true': pg.locator('[data-obask]').first.click()
            if pg.locator('[data-obbody]').count(): pg.click('[data-obbody]'); pg.wait_for_timeout(100)
            pg.locator('[data-obdone]').click()
            if PERSONA == 'antoine':
                pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.goal={main:'muscle',second:'move',adj:{}};s.goalAt=Date.now();localStorage.setItem('wm-state',JSON.stringify(s))}")
            log['onboarding'] = pg.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('wm-state'));return {goal:s.goal,plan:s.plan,level:s.level,ans:s.ans,showAll:s.showAll,bodyAsk:s.bodyAsk}})()")
        else:
            finish_onb(pg)
    except Exception as e:
        finding(0, 'harness', 'onboarding failed: ' + str(e)[:200])
    pg.wait_for_timeout(200)

    def st():
        return pg.evaluate("JSON.parse(localStorage.getItem('wm-state')||'{}')")

    def nav(h):
        return pg.evaluate("""h=>new Promise(r=>{const t=performance.now();if(location.hash==='#'+h){r(0);return}
          addEventListener('hashchange',()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(performance.now()-t))),{once:true});location.hash=h})""", h)

    def text():
        return pg.inner_text('#app')

    def scan(day, where):
        t = text()
        m = BAD.search(t)
        if m: finding(day, 'text', f'bad token "{m.group(0)}" on {where}', ctx=t[max(0, m.start() - 80):m.end() + 40])
        try: pg.wait_for_function("document.getAnimations().filter(a=>a.playState==='running'&&a.effect&&a.effect.getComputedTiming().iterations!==Infinity).length===0", timeout=3000)
        except Exception: pass
        sw = pg.evaluate('document.documentElement.scrollWidth')
        if sw > 391: finding(day, 'layout', f'horizontal overflow {sw}px on {where}')
        if errs:
            for e in errs: finding(day, 'error', e, where=where)
            errs.clear()

    def close_ov():
        pg.evaluate("(()=>{const o=document.getElementById('ov');if(!o.hidden){const c=o.querySelector('[data-close]');c&&c.click()}})()")
        pg.wait_for_timeout(60)

    weight = {'antoine': 93.0, 'grandma': 71.0}.get(PERSONA, 80.0)
    prog = {}
    stuck_active = 0
    for d in range(DAYS):
        day = START + datetime.timedelta(days=d)
        ds = day.strftime('%Y-%m-%d')
        a = plan_for(d)
        rec = dict(day=d, date=ds, act={k: v for k, v in a.items() if k != 'extra'}, extra=a['extra'])
        pg.clock.set_system_time(day.replace(hour=a['hour'], minute=rng.randint(0, 50)))
        t0 = time.time()
        pg.goto(U + '#menu'); pg.wait_for_timeout(300); pg.reload()
        pg.wait_for_timeout(150)
        rec['load_ms'] = round((time.time() - t0) * 1000)
        close_ov()
        # leftover active workout?
        live = pg.evaluate("(()=>{try{return !!JSON.parse(localStorage.getItem('wm-active'))}catch(e){return false}})()")
        if live:
            stuck_active += 1
            rec['live_left_open'] = True
            h = pg.evaluate('location.hash')
            finding(d, 'ux', f'active workout still open on app open (hash {h}); app opens locked to that session', once='live')
            # user cancels it
            try:
                pg.click('#cancel', timeout=2000); pg.click('[data-cancelok]', timeout=2000); pg.wait_for_timeout(150)
            except Exception as e:
                finding(d, 'ux', 'could not cancel stale workout: ' + str(e)[:120])
            pg.goto(U + '#menu'); pg.wait_for_timeout(300); pg.reload(); pg.wait_for_timeout(120)
        scan(d, 'menu')
        t = text()
        rec['hero'] = pg.locator('#app .hero h2').first.inner_text() if pg.locator('#app .hero h2').count() else None
        rec['rest'] = 'Rest day' in t[:600]
        rec['checkin_shown'] = pg.locator('[data-sck]').count() > 0
        rec['sorebar'] = pg.locator('.sorebar .t').first.inner_text() if pg.locator('.sorebar .t').count() else None
        rec['bodycard'] = pg.locator('[data-bnag]').count() > 0
        m = re.search(r'(\d+) of (\d+) workouts', t)
        rec['week'] = m.group(0) if m else None
        rec['daystat'] = pg.locator('#app .dstat, #app .daystat').first.inner_text()[:120] if pg.locator('#app .dstat, #app .daystat').count() else None
        rec['banner'] = t[:260].replace('\n', ' | ')
        rec['seen'] = pg.evaluate("""(()=>{const v=e=>e&&e.offsetParent;const hero=document.querySelector('#app .hero:not(.done)');
          return {heroTags:hero?(hero.querySelector('.htg')||{}).textContent||'':'',ranks:[...document.querySelectorAll('#app .rkn')].filter(v).length,
          menus:[...document.querySelectorAll('#app .sgm')].filter(v).length,tips:[...document.querySelectorAll('#app .tip1')].filter(v).length,
          words:(document.getElementById('app').innerText.match(/\\S+/g)||[]).length,groups:document.querySelectorAll('#app .grp').length,
          picks:[...document.querySelectorAll('#app .hero a.btn[href^="#s-"], #app a.rk[href^="#s-"]')].map(a=>[a.getAttribute('href').slice(3),(a.closest('.rw,.hero').querySelector('h2,.t')||{}).textContent,(a.closest('.rw,.hero').querySelector('.lvl')||{}).textContent])}})()""")
        # check-in
        if rec['checkin_shown'] and a['checkin']:
            if a['checkin'] == 'upd':
                pg.click('.sorebar [data-sore]'); pg.wait_for_timeout(100)
                pg.locator('[data-sev="0"]').click(); pg.click('[data-soreok]'); pg.wait_for_timeout(150)
            else:
                pg.click(f'[data-sck="{a["checkin"]}"]'); pg.wait_for_timeout(150)
            rec['checkin'] = a['checkin']
            scan(d, 'after checkin')
        # weekly body check-in
        if rec['bodycard'] and a['weigh']:
            weight += rng.uniform(-.6, .4)
            pg.locator('#app [data-bopen]').first.click(); pg.wait_for_timeout(100)
            unit = st().get('unit', 'kg')
            val = weight if unit == 'kg' else weight * 2.20462
            pg.fill('#bw', f'{val:.1f}'); pg.click('[data-bsave]'); pg.wait_for_timeout(120)
            rec['weighed'] = round(weight, 1)
        # soreness
        if a['sore']:
            area, sev = a['sore']
            try:
                if pg.locator('.sorebar [data-sore]').count(): pg.locator('.sorebar [data-sore]').first.click()
                else: pg.locator('#app [data-sore]').first.click()
                pg.wait_for_timeout(100)
                b2 = pg.locator(f'[data-sorek="{area}"]')
                if b2.count() and b2.get_attribute('aria-pressed') != 'true': b2.click()
                pg.locator(f'[data-sev="{sev}"]').click(); pg.click('[data-soreok]'); pg.wait_for_timeout(150)
                rec['sore_set'] = [area, sev]
                rec['hero_after_sore'] = pg.locator('#app .hero h2').first.inner_text() if pg.locator('#app .hero h2').count() else None
                scan(d, 'after sore')
            except Exception as e:
                finding(d, 'harness', 'sore flow failed: ' + str(e)[:160]); close_ov()
        # extras (chaos)
        for x in a['extra']:
            try:
                if x == 'unit':
                    nav('settings'); pg.wait_for_timeout(80)
                    u = st().get('unit', 'kg'); seg = pg.locator(f'#app [data-u="{"lb" if u == "kg" else "kg"}"]')
                    if seg.count(): seg.first.click()
                    else: finding(d, 'harness', 'unit toggle not found on history')
                elif x == 'never':
                    nav('menu'); pg.locator('#app .rkw [data-sg]').first.click(); pg.wait_for_timeout(80); pg.click('[data-sgnv]')
                elif x == 'nottoday':
                    nav('menu'); pg.locator('#app [data-sg]').first.click(); pg.wait_for_timeout(80); pg.click('[data-sgnt]')
                elif x == 'plan':
                    nav('menu'); pg.click('[data-pledit]'); pg.wait_for_timeout(60); pg.click('[data-pladd]'); pg.wait_for_timeout(80)
                    n = pg.locator('#pll [data-pl]').count(); pg.locator('#pll [data-pl]').nth(rng.randrange(n)).click(); close_ov()
                    pg.click('[data-pledit]')
                elif x == 'target':
                    nav('menu'); pg.click('[data-pledit]'); pg.wait_for_timeout(60)
                    if pg.locator('[data-tgt]').count(): pg.click(f'[data-tgt="{rng.choice(["-1", "1"])}"]')
                    pg.click('[data-pledit]')
                elif x == 'histedit':
                    H = st().get('hist', [])
                    if H:
                        e = rng.choice(H); nav('h-%d' % e['ts']); pg.wait_for_timeout(80)
                        if pg.locator('[data-hedit]').count():
                            pg.click('[data-hedit]'); pg.wait_for_timeout(80)
                            if pg.locator('#hnote').count(): pg.fill('#hnote', 'edited on day %d' % d)
                            if pg.locator('[data-hdone]').count(): pg.click('[data-hdone]')
                        scan(d, 'history entry edit')
                elif x == 'delete':
                    H = st().get('hist', [])
                    if H:
                        e = rng.choice(H); nav('h-%d' % e['ts']); pg.wait_for_timeout(80)
                        if pg.locator('[data-del]').count():
                            pg.locator('[data-del]').first.click(); pg.wait_for_timeout(80)
                            if pg.locator('[data-delok]').count(): pg.locator('[data-delok]').first.click()
                elif x == 'restday':
                    nav('menu')
                    if pg.locator('[data-restday]').count(): pg.locator('[data-restday]').first.click()
                elif x == 'calday':
                    nav('cal'); pg.wait_for_timeout(80)
                    n = pg.locator('.dy').count()
                    if n: pg.locator('.dy').nth(rng.randrange(n)).click(); pg.wait_for_timeout(80); scan(d, 'calendar day sheet'); close_ov()
                elif x == 'clock':
                    nav('settings'); pg.click('[data-clk]')
                close_ov(); scan(d, 'extra ' + x)
            except Exception as e:
                finding(d, 'harness', f'extra {x} failed: ' + str(e)[:160]); close_ov()
        nav('menu'); pg.wait_for_timeout(80)
        # workouts
        done = []
        n_sess = a['sessions'] + (1 if a['abandon'] else 0)
        for k in range(n_sess):
            try:
                nav('menu'); pg.wait_for_timeout(60)
                if k >= 1:
                    if pg.locator('[data-again]').count():
                        pg.click('[data-again]'); pg.wait_for_timeout(100)
                        rec.setdefault('again_list', pg.inner_text('#app')[:0])
                    links = pg.eval_on_selector_all('#app a.rk[href^="#s-"], #app .hero a.btn[href^="#s-"]', 'e=>e.map(x=>x.getAttribute("href"))')
                else:
                    links = pg.eval_on_selector_all('#app .hero a.btn[href^="#s-"], #app a.rk[href^="#s-"]', 'e=>e.map(x=>x.getAttribute("href"))')
                if not links:
                    links = pg.eval_on_selector_all('#app a[href^="#s-"]', 'e=>e.map(x=>x.getAttribute("href"))')
                if not links:
                    finding(d, 'ux', 'no workout link on Workouts page'); break
                if a['follow'] == 'feel':
                    names = pg.eval_on_selector_all('#app .hero a.btn[href^="#s-"], #app a.rk[href^="#s-"]', 'e=>e.map(x=>[x.getAttribute("href"),(x.closest(".rw,.hero").querySelector("h2,.t")||{}).textContent||""])')
                    y = log['days'][-1]['done'] if log['days'] else []
                    pick = None
                    cardio = lambda n: any(w in n for w in ['Run', 'Bike', 'Swim', 'Interval', 'Walk', 'Ride', 'Cardio'])
                    if a.get('cardio_day') or k >= 1:
                        pick = next((h for h, n in names if cardio(n)), None)
                    if not pick:
                        ok = [(h, n) for h, n in names if not (h in y) and not ('Full Body' in n and any('full' in x for x in y))]
                        pick = ok[0][0] if ok else (names[0][0] if names else links[0])
                    rec.setdefault('feel', []).append(dict(pick=pick, top=names[0][0] if names else None, cardio_wanted=bool(a.get('cardio_day') or k >= 1), cardio_offered=any(cardio(n) for h, n in names)))
                    sid = pick
                else:
                    sid = links[0] if a['follow'] else rng.choice(links)
                nav(sid[1:]); pg.wait_for_timeout(80); scan(d, 'session ' + sid)
                if not pg.locator('#start').count():
                    finding(d, 'ux', f'no Start button on {sid}'); break
                pg.click('#start'); pg.wait_for_timeout(100)
                # log weights on up to 3 exercises
                rx = pg.locator('#app .rxw[data-rxe]')
                for i in range(0 if a.get('noweights') else min(4, rx.count())):
                    key = rx.nth(i).get_attribute('data-rxe')
                    rx.nth(i).click(); pg.wait_for_timeout(60)
                    if pg.locator('#wv0').count():
                        cur = pg.input_value('#wv0')
                        try: v = float(cur.replace(',', '.')) if cur else 20.0
                        except ValueError: v = 20.0
                        if v <= 0: v = 10
                        if rng.random() < (.35 if PERSONA == 'antoine' else .3): v += 2.5
                        pg.fill('#wv0', f'{v:g}')
                        prog.setdefault(key, []).append(v)
                    pg.click('[data-rxsave]') if pg.locator('[data-rxsave]').count() else close_ov()
                    pg.wait_for_timeout(50)
                # finish sets in order with the set button, sometimes undo one or start a rest by hand (DESIGN.md 4ad)
                for _ in range(rng.randint(0, 12)):
                    sb = pg.locator('#app [data-xset]')
                    if not sb.count(): break
                    pick_i = rng.randrange(sb.count()); lk = sb.nth(pick_i).get_attribute('data-xset')
                    before = pg.evaluate("k=>{const x=liveOne(k);const N=setCnt(rxOf(curSid,k,x[2]));return[sdN(k,N),N]}", lk)
                    sb.nth(pick_i).click(); pg.wait_for_timeout(40)
                    after = pg.evaluate("k=>{const x=liveOne(k);const N=setCnt(rxOf(curSid,k,x[2]));return sdN(k,N)}", lk)
                    if after != before[0] + 1: finding(d, 'error', f'set button on {lk} went from {before[0]} to {after} of {before[1]}')
                    r = rng.random()
                    if r < .1 and pg.locator('#app [data-xund]').count(): pg.locator('#app [data-xund]').first.click(); pg.wait_for_timeout(40)
                    elif r < .2 and pg.locator('#app [data-xrest]').count(): pg.locator('#app [data-xrest]').first.click(); pg.wait_for_timeout(40)
                scan(d, 'sets marked ' + sid)
                if a['abandon'] and k == n_sess - 1:
                    rec['abandoned'] = sid; break
                cur = datetime.datetime.fromtimestamp(pg.evaluate('Date.now()') / 1000, datetime.timezone.utc).replace(tzinfo=None)
                pg.clock.set_system_time(cur + datetime.timedelta(minutes=rng.randint(20, 70)))
                pg.click('#finish'); pg.wait_for_timeout(100)
                if not pg.locator('[data-finv]').count():
                    finding(d, 'ux', 'finish dialog missing'); continue
                ef = a['effort']
                pg.click(f'[data-finv="{ef if ef is not None else "x"}"]'); pg.wait_for_timeout(150)
                if pg.evaluate("!!tm") or not pg.locator('#tmm').is_hidden(): finding(d, 'error', 'a timer is still running after the workout finished')
                done.append(sid)
                scan(d, 'after finish')
            except Exception as e:
                finding(d, 'harness', f'workout {k} failed: ' + str(e)[:200]); close_ov()
        rec['done'] = done
        # periodic heavy page checks
        if d % 10 == 9 or d == DAYS - 1:
            perf = {}
            for h in ['menu', 'prog', 'history', 'cal', 'account', 'settings', 'body', 'sore', 'howrec', 'recs', 'lib', 'lib-w', 'lib-x', 'lib-x-legs']:
                try:
                    perf[h] = round(nav(h)); pg.wait_for_timeout(40); scan(d, h)
                except Exception as e:
                    finding(d, 'error', f'nav {h}: ' + str(e)[:150])
            # progress ranges
            nav('prog'); pg.wait_for_timeout(60)
            for btn in pg.locator('#app [data-pr]').all():
                try: btn.click(); pg.wait_for_timeout(40); scan(d, 'prog range')
                except Exception: pass
            perf['day'] = d
            log['perf'].append(perf)
            size = pg.evaluate("(localStorage.getItem('wm-state')||'').length")
            log['storage'].append(dict(day=d, bytes=size, hist=len(st().get('hist', []))))
        log['days'].append(rec)
        if d % 25 == 0:
            print(PERSONA, d, rec.get('hero'), len(log['findings']), flush=True)
            json.dump(log, open(OUT, 'w'), indent=1, default=str)
    # final state
    S = st()
    log['final'] = dict(hist=len(S.get('hist', [])), body=len(S.get('body', {})), soreDays=len(S.get('soreDays', {})),
                        plan=S.get('plan'), target=S.get('target'), never=S.get('never'), unit=S.get('unit'),
                        bytes=len(json.dumps(S)), prog={k: v[-5:] for k, v in prog.items()})
    pg.screenshot(path=f'out/{PERSONA}_end.png', full_page=True)
    json.dump(log, open(OUT, 'w'), indent=1, default=str)
    print('DONE', PERSONA, len(log['findings']))
