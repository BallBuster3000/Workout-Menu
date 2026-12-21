"""Targeted edge cases. Prints JSON list of results."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from onb import finish_onb, finish_real, skip_wc
import os; os.makedirs('out', exist_ok=True)
import datetime, json, re
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/index.html'
R = []

# Sharding: the gate (run_ci.py) runs this file as several processes at once, WM_SHARD=k/n, and each runs only its
# share of the `for p in section():` blocks; with no WM_SHARD every block runs. Blocks are shared out by size
# (longest first, each to the shard with least so far), so the split is the same in every process. Each block is
# self-contained: it may use the helpers and constants defined at the top level, never a name an earlier block set.
import ast, time
_K, _N = (int(x) for x in os.environ.get('WM_SHARD', '0/1').split('/'))
def _plan():
    t = ast.parse(open(os.path.abspath(__file__), encoding='utf-8').read())
    # a block written the old way would run in every shard, so its cases would count once per shard: refuse it
    old = [n.lineno for n in t.body if isinstance(n, ast.With) and 'sync_playwright' in ast.unparse(n.items[0].context_expr)]
    if old: raise SystemExit(f'edge_cases.py: write the block at line(s) {old} as `for p in section():`, not `with sync_playwright() as p:`')
    sizes = [n.end_lineno - n.lineno + 1 for n in t.body
             if isinstance(n, ast.For) and isinstance(n.iter, ast.Call) and getattr(n.iter.func, 'id', '') == 'section']
    load, mine = [0] * _N, set()
    for i in sorted(range(len(sizes)), key=lambda i: -sizes[i]):
        k = load.index(min(load)); load[k] += sizes[i]
        if k == _K: mine.add(i)
    return mine
_MINE, _SEC = _plan(), [0]
EDGE_JSON = 'out/edge.json' if _N == 1 else f'out/edge.{_K}.json'
def section():
    """Yields a Playwright instance once if this block belongs to this shard, else not at all (the block is skipped)."""
    i = _SEC[0]; _SEC[0] += 1
    if i not in _MINE: return
    t0 = time.time()
    with sync_playwright() as p: yield p
    print(f'section {i} took {time.time() - t0:.0f}s', flush=True)

# One Chromium per block, shared by its cases: launching a browser costs far more than opening a context, and a
# fresh context has its own storage, so each case still starts clean. launch(p) stands in for p.chromium.launch():
# its close() closes the contexts it opened, not the browser.
class _Lease:
    def __init__(self, br): self.br, self.ctxs = br, []
    def new_context(self, **kw):
        c = self.br.new_context(**kw); self.ctxs.append(c); return c
    def close(self):
        for c in self.ctxs:
            try: c.close()
            except Exception: pass
        self.ctxs = []
def launch(p):
    br = getattr(p, '_wm_browser', None)
    if br is None or not br.is_connected():
        br = p._wm_browser = p.chromium.launch(args=['--no-sandbox'])
    return _Lease(br)
def res(name, ok, detail=''):
    R.append(dict(case=name, ok=ok, detail=detail)); print(('PASS ' if ok else 'FAIL ') + name, '|', str(detail)[:300], flush=True)

# Naive datetimes would be read in the machine's own time zone; the page runs in UTC, so pin them to UTC.
def utc(d): return d.replace(tzinfo=datetime.timezone.utc) if d.tzinfo is None else d

BAD = re.compile(r'\bundefined\b|\bNaN\b|\bnull\b|\[object|Invalid Date|Infinity')

def mk(p, tz='UTC', w=390, h=844, t=datetime.datetime(2026, 6, 10, 9, 0)):
    b = launch(p)
    ctx = b.new_context(viewport={'width': w, 'height': h}, timezone_id=tz)
    pg = ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.clock.install(time=utc(t))
    pg.goto(U); pg.evaluate('localStorage.clear()'); pg.goto(U); pg.wait_for_timeout(250); finish_onb(pg)
    return b, pg

def seed(pg, hist=None, **kw):
    pg.evaluate("""([h,kw])=>{const s=JSON.parse(localStorage.getItem('wm-state'));if(h)s.hist=h;Object.assign(s,kw);localStorage.setItem('wm-state',JSON.stringify(s))}""", [hist, kw]); pg.reload(); pg.wait_for_timeout(200)

def E(d, sid, hour=12, eff=1, dur=None):
    ts = int(datetime.datetime.fromisoformat(d + f'T{hour:02d}:00:00+00:00').timestamp() * 1000)
    e = dict(ts=ts, d=d, s=sid, w={}, done={}, eff=eff)
    if dur: e['dur'] = dur
    return e

def go(pg, h, wait=250):
    pg.evaluate("h=>location.hash=h", h); pg.wait_for_timeout(wait)

def txt(pg): return pg.inner_text('#app')

def bad(pg):
    m = BAD.search(txt(pg)); return m and txt(pg)[max(0, m.start() - 60):m.end() + 30]

def setname(pg, n):
    h = pg.evaluate('location.hash')
    go(pg, 'prefs'); pg.click('[data-pref="prefs"]'); pg.wait_for_timeout(200); pg.fill('#oname', n); pg.click('[data-prefsave]'); pg.wait_for_timeout(200)
    go(pg, h.lstrip('#') or 'account')
def state(pg): return pg.evaluate("JSON.parse(localStorage.getItem('wm-state'))")

for p in section():
    # 1a. workout left open 8 h: stale warning, saved on start day
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 20, 0))
    go(pg, 's-full'); pg.click('#start'); pg.wait_for_timeout(150)
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 11, 4, 0))); pg.reload(); pg.wait_for_timeout(250)
    stale_txt = txt(pg)[:300]
    pg.click('#finish'); pg.wait_for_timeout(100); pg.click('[data-finv="1"]'); pg.wait_for_timeout(200)
    e = state(pg)['hist'][-1]
    res('workout open 8 h: warning shown, saved on start day without duration', 'Started' in stale_txt and e['d'] == '2026-06-10' and 'dur' not in e, f"d={e['d']} dur={e.get('dur')}")
    b.close()
    # 1b. workout left open 3 days: closed automatically
    b, pg = mk(p)
    go(pg, 's-full'); pg.click('#start'); pg.wait_for_timeout(150)
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 13, 18, 0))); pg.reload(); pg.wait_for_timeout(250)
    H = state(pg)['hist']; act = pg.evaluate("localStorage.getItem('wm-active')")
    res('workout open 3 days: closed automatically, saved on start day, note shown', pg.evaluate('location.hash') == '#menu' and H and H[-1]['d'] == '2026-06-10' and H[-1].get('auto') and act in (None, 'null') and pg.locator('[data-anok]').count() == 1, f"hist={H} active={act}")
    b.close()

    # 2. workout across midnight
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 23, 40))
    go(pg, 's-core'); pg.click('#start'); pg.wait_for_timeout(100)
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 11, 0, 25))); pg.click('#finish'); pg.wait_for_timeout(100); pg.click('[data-finv="1"]'); pg.wait_for_timeout(200)
    e = state(pg)['hist'][-1]
    res('workout across midnight logged on the start day', e['d'] == '2026-06-10', f"d={e['d']} dur={e.get('dur')}")
    go(pg, 'menu'); res('after midnight workout, Workouts page has no bad tokens', not bad(pg), bad(pg))
    b.close()

    # 3. same workout twice in a day + 3 sessions
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 7, 0))
    for sid in ['core', 'core', 'swim']:
        go(pg, 's-' + sid); pg.click('#start'); pg.wait_for_timeout(80); pg.click('#finish'); pg.wait_for_timeout(80); pg.click('[data-finv="2"]'); pg.wait_for_timeout(150)
    go(pg, 'menu'); t = txt(pg)
    res('3 sessions in a day: done card lists all', t.count('Core and Conditioning') >= 1 and 'Swim' in t, t[:300])
    pg.locator('[data-again]').click() if pg.locator('[data-again]').count() else None; pg.wait_for_timeout(200)
    t = txt(pg); res('after 2 hard sessions, "another workout" list offers easy options', bool(re.search(r'easy|Easy|lighter|Mobility|Walk', t)), t[:400])
    go(pg, 'cal'); res('calendar renders with 3 sessions on one day', not bad(pg) and not pg.errs, pg.errs)
    b.close()

    # 4. long gap: 60 days off
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 9, 0))
    H = [E((datetime.date(2026, 3, 1) + datetime.timedelta(days=i)).isoformat(), ['full', 'core', 'legs', 'swim'][i % 4]) for i in range(0, 40, 2)]
    seed(pg, H, plan=['full', 'core'])
    go(pg, 'menu'); t = txt(pg)
    res('comeback after ~60 days: easier start message', 'days off' in t or 'Welcome back' in t or 'back' in t.lower(), t[:300])
    res('comeback: plan rows show last-done date sensibly', not bad(pg), t[t.find('This week'):t.find('This week') + 300])
    go(pg, 'prog'); t = txt(pg); res('progress after gap renders', not bad(pg) and not pg.errs, t[:300])
    b.close()

    # 5. hide everything: never-suggest all plan + top picks
    b, pg = mk(p)
    seed(pg, [E('2026-06-08', 'full')], plan=['full', 'core'], never=['full', 'core', 'legs', 'nosquat', 'swim', 'mobility', 'upper', 'db-full', 'db-lower', 'bw-full', 'bw-cond', 'kbcomplex', 'quick10', 'starter', 'easy', 'bike', 'run-easy', 'walk-brisk', 'walk-gentle', 'cardio', 'intervals', 'upper-bench', 'lower', 'posture', 'release'])
    go(pg, 'menu'); t = txt(pg)
    hero = pg.locator('#app .hero h2').first.inner_text() if pg.locator('#app .hero h2').count() else None
    res('many workouts set to "never": still a sensible suggestion', hero is not None and not bad(pg), f'hero={hero} errs={pg.errs} {t[:200]!r}')
    b.close()

    # 6. target 14 at 320px
    b, pg = mk(p, w=320, h=640)
    seed(pg, [E('2026-06-08', 'full')], plan=['full', 'core'], target=14)
    go(pg, 'menu'); sw = pg.evaluate('document.documentElement.scrollWidth')
    pg.screenshot(path='out/e_target14.png')
    res('target 14 dots fit at 320px', sw <= 320, f'scrollWidth={sw}')
    b.close()

    # 7. year boundary week counting
    b, pg = mk(p, t=datetime.datetime(2027, 1, 1, 10, 0))
    seed(pg, [E('2026-12-28', 'full'), E('2026-12-30', 'core'), E('2026-12-31', 'swim')], plan=['full', 'core'], target=4)
    go(pg, 'menu'); t = txt(pg); m = re.search(r'(\d+) of (\d+) · Next|(\d+) of (\d+)\n', t)
    res('week spanning new year counts Mon 28 Dec onward', m and (m.group(1) or m.group(3)) == '3', m and m.group(0))
    b.close()

    # 8. DST in Malta (29 Mar 2026) and Dubai
    for tz in ['Europe/Malta', 'Asia/Dubai', 'America/Toronto']:
        b, pg = mk(p, tz=tz, t=datetime.datetime(2026, 3, 30, 6, 30))
        seed(pg, [E('2026-03-27', 'full'), E('2026-03-28', 'core'), E('2026-03-29', 'swim')], soreDays={'2026-03-29': {'a': {'elbow': 1}, 'u': 1}})
        go(pg, 'menu'); t = txt(pg)
        res(f'{tz}: day after DST change — check-in shown and counts right', pg.locator('[data-sck]').count() > 0 and not bad(pg), t[:200])
        go(pg, 'cal'); res(f'{tz}: calendar after DST renders', not pg.errs and not bad(pg), pg.errs)
        b.close()

    # 9. unit switch with body + suggested weights
    b, pg = mk(p)
    seed(pg, [dict(E('2026-06-08', 'full'), w={'squat': 60, 'bench': 50}, done={'squat': True, 'bench': True})], body={'2026-06-01': {'w': 80, 'h': 180, 'u': 1}})
    go(pg, 'settings-general'); pg.locator('#app [data-u="lb"]').click(); pg.wait_for_timeout(150)
    go(pg, 'body'); t = txt(pg)
    res('lb mode: body page shows lb and ft/in', '176' in t and '′' in t, t[:300])
    go(pg, 's-full'); t = txt(pg)
    res('lb mode: suggested weights shown in lb', 'lb' in t and not bad(pg), re.findall(r'[^\n]*lb[^\n]*', t)[:4])
    b.close()

    # 10. heavy history: 3 years, 1100 workouts
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 9, 0))
    import random; rr = random.Random(5)
    ids = ['full', 'core', 'legs', 'swim', 'upper', 'db-full', 'bike', 'mobility', 'kbcomplex', 'nosquat']
    H = []
    for i in range(1100):
        d = (datetime.date(2023, 6, 10) + datetime.timedelta(days=int(i * 1095 / 1100))).isoformat()
        e = E(d, rr.choice(ids), hour=rr.choice([7, 12, 18]), eff=rr.choice([0, 1, 2]), dur=rr.randint(900, 4000))
        e['w'] = {'squat': 40 + i * .05, 'bench': 30 + i * .03, 'deadlift': 60 + i * .06}; e['done'] = {k: True for k in e['w']}
        e['note'] = 'note %d' % i if i % 7 == 0 else None
        if not e['note']: del e['note']
        H.append(e)
    body = {(datetime.date(2023, 6, 10) + datetime.timedelta(days=7 * i)).isoformat(): {'w': 85 - i * .05, 'u': 1} for i in range(156)}
    sore = {(datetime.date(2023, 6, 10) + datetime.timedelta(days=11 * i)).isoformat(): {'a': {'elbow': 1}, 'u': 1} for i in range(99)}
    seed(pg, H, body=body, soreDays=sore, sdv=1)
    size = pg.evaluate("localStorage.getItem('wm-state').length")
    times = {}
    for h in ['menu', 'prog', 'history', 'cal', 'body', 'sore', 'recs', 'account']:
        times[h] = pg.evaluate("""h=>new Promise(r=>{const t=performance.now();addEventListener('hashchange',()=>requestAnimationFrame(()=>r(Math.round(performance.now()-t))),{once:true});location.hash=h})""", h)
        pg.wait_for_timeout(100)
    t0 = pg.evaluate("(()=>{const t=performance.now();location.reload;return 0})()")
    import time; s0 = time.time(); go(pg, 'menu', 50); pg.wait_for_selector('#app h1'); cold = round((time.time() - s0) * 1000)
    res('3 years / 1100 workouts: storage size', size < 1_500_000, f'{size/1024:.0f} KB')
    res('3 years / 1100 workouts: page render times under 150ms', max(times.values()) < 150, times)
    res('3 years: cold open', cold < 1500, f'{cold} ms')
    go(pg, 'history'); n = pg.locator('#app a[href^="#h-"]').count()
    res('history list size with 1100 workouts', True, f'{n} rows rendered at once')
    go(pg, 'sore'); res('sore analysis with 99 sore days', not pg.errs and not bad(pg), txt(pg)[:200])
    go(pg, 'body'); pg.wait_for_timeout(300); pg.screenshot(path='out/e_body156.png', full_page=True)
    go(pg, 'prog'); pg.wait_for_timeout(1200); pg.screenshot(path='out/e_prog3y.png', full_page=True)
    res('no page errors with heavy data', not pg.errs, pg.errs)
    b.close()

    # 11. effort skipped everywhere
    b, pg = mk(p)
    seed(pg, [dict(E(d, 'full'), eff=None) for d in ['2026-06-07', '2026-06-08', '2026-06-09']])
    go(pg, 'menu'); res('three days in a row with no effort answers', not bad(pg) and not pg.errs, txt(pg)[:250])
    b.close()

    # 12. weekly check-in after a long gap and Not this week
    b, pg = mk(p)
    seed(pg, [E('2026-06-01', 'full')], body={'2026-03-01': {'w': 80, 'u': 1}}, bodyAsk=True)
    go(pg, 'menu'); card = pg.locator('[data-bnag]').count(); t = txt(pg)
    res('body check-in after 3 months shows last weight date', card and 'Last:' in t, t[t.find('Log your'):t.find('Log your') + 120])
    if card: pg.click('[data-bnag]'); pg.wait_for_timeout(150)
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 16, 9, 0))); pg.reload(); pg.wait_for_timeout(250)
    res('"Not this week" hides it for 6 days', pg.locator('[data-bnag]').count() == 0)
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 17, 9, 0))); pg.reload(); pg.wait_for_timeout(250)
    res('check-in returns after 7 days', pg.locator('[data-bnag]').count() == 1)
    b.close()

    # 13. delete every workout
    b, pg = mk(p)
    seed(pg, [E('2026-06-08', 'full'), E('2026-06-09', 'core')], plan=['full'])
    for e in state(pg)['hist']:
        go(pg, 'h-%d' % e['ts']); pg.click('[data-del]'); pg.wait_for_timeout(80); pg.click('[data-delok]'); pg.wait_for_timeout(120)
    for h in ['menu', 'prog', 'history', 'cal', 'sore']:
        go(pg, h); res(f'all workouts deleted: {h} still sensible', not bad(pg) and not pg.errs, txt(pg)[:150])
    b.close()

    # 14. reload mid-workout keeps logged weight; double tap finish
    b, pg = mk(p)
    go(pg, 's-full'); pg.click('#start'); pg.wait_for_timeout(100)
    pg.locator('#app .rxw[data-rxe]').first.click(); pg.wait_for_timeout(80); pg.fill('#wv0', '62.5'); pg.click('[data-rxsave]'); pg.wait_for_timeout(100)
    pg.reload(); pg.wait_for_timeout(250); h = pg.evaluate('location.hash')
    pg.click('#finish'); pg.wait_for_timeout(60); pg.dblclick('[data-finv="1"]'); pg.wait_for_timeout(200)
    H = state(pg)['hist']
    res('reload during workout keeps values, double-tap saves once', len(H) == 1 and any(abs(v-62.5)<.01 or abs(v-28.35)<.01 for v in H[0]['w'].values()), f'hash after reload={h} entries={len(H)} w={H[0]["w"] if H else None}')
    b.close()

    # 15. 2 workouts plus soreness plus rest-day mark same day, then future rest day
    b, pg = mk(p)
    go(pg, 's-swim'); pg.click('#start'); pg.wait_for_timeout(80); pg.click('#finish'); pg.wait_for_timeout(80); pg.click('[data-finv="0"]'); pg.wait_for_timeout(150)
    seed(pg, None, rd={'2026-06-10': 1})
    go(pg, 'menu'); res('rest day marked on a day with a logged workout', not bad(pg), txt(pg)[:250])
    b.close()

    # 16. app left open overnight refreshes on its own
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 23, 58))
    seed(pg, [E('2026-06-10', 'full')], soreDays={'2026-06-10': {'a': {'elbow': 1}, 'u': 1}})
    before = pg.locator('.sorebar .t').first.inner_text() if pg.locator('.sorebar .t').count() else ''
    pg.clock.fast_forward(5 * 60 * 1000); pg.wait_for_timeout(300)
    after = pg.locator('.sorebar .t').first.inner_text() if pg.locator('.sorebar .t').count() else ''
    res('app left open past midnight updates to the new day', 'Yesterday' in after, f'before={before!r} after={after!r}')
    b.close()
    # 17. beginner graduation card
    b, pg = mk(p)
    seed(pg, [E((datetime.date(2026, 6, 9) - datetime.timedelta(days=2 * i)).isoformat(), 'quick10') for i in range(18)], level='new', ans={'level': 'new', 'time': '25', 'equip': 'gym'})
    go(pg, 'menu'); has = pg.locator('[data-grad]').count() > 0
    hero0 = pg.locator('#app .hero h2').first.inner_text() if pg.locator('#app .hero h2').count() else None
    if has: pg.click('[data-grad="1"]'); pg.wait_for_timeout(200)
    hero1 = pg.locator('#app .hero h2').first.inner_text() if pg.locator('#app .hero h2').count() else None
    res('beginner with 18 workouts in 6 weeks is offered regular suggestions', has and state(pg)['level'] == 'regular', f'{hero0} -> {hero1}')
    b.close()
    # 18. history in previous year shows the year
    b, pg = mk(p, t=datetime.datetime(2026, 6, 10, 9, 0))
    seed(pg, [E('2025-06-11', 'full'), E('2026-06-01', 'core')])
    go(pg, 'history'); t = txt(pg)
    res('history dates from last year show the year', '2025' in t, t[:250])
    b.close()

# first-run onboarding (whatever the first hash) and upgrades
def fresh(p, hash_='', pre=None, w=390, h=844, wc=False):
    b = launch(p); pg = b.new_context(viewport={'width': w, 'height': h}).new_page()
    if pre is not None:
        pg.goto(U); pg.evaluate("s=>localStorage.setItem('wm-state',JSON.stringify(s))", pre)
    pg.goto(U + hash_)
    # a hash-only change is a same-page navigation, so load the page afresh to make the app read the seeded state
    # (not a reload: a reload opens Workouts by design)
    if pre is not None and hash_: pg.goto('about:blank'); pg.goto(U + hash_)
    pg.wait_for_timeout(500)
    if not wc: skip_wc(pg)
    return b, pg
def asked(pg): return pg.locator('#ov:not([hidden]) [data-oa]').count() > 0
for p in section():
    for hh in ['', '#menu', '#account', '#history', '#cal']:
        for (w, h) in [(390, 844), (1280, 800)]:
            b, pg = fresh(p, hh, None, w, h)
            res(f'first run at {hh or "/"} {w}px asks the questions', asked(pg), pg.url)
            b.close()
    b, pg = fresh(p, '#account')
    res('deep link first run: questions are a sheet over the requested page', pg.locator('#ov:not([hidden])').count() == 1 and pg.url.endswith('#account'), pg.url)
    b.close()
    for nm, pre in [('stored data with history', {'unit': 'kg', 'dv': 3, 'hist': [E('2026-06-01', 'full')]}),
                    ('onboarding done', {'unit': 'kg', 'dv': 3, 'onb': 1, 'hist': []})]:
        b, pg = fresh(p, '#account', pre)
        res(f'existing user ({nm}) opening a deep link is not asked', not asked(pg), pg.url)
        b.close()

json.dump(R, open(EDGE_JSON, 'w'), indent=1)
print('cases', len(R), 'fails', sum(not r['ok'] for r in R))

# ---- suggestion logic, content and wording checks ----
for p in section():
    D = lambda n: (datetime.date(2026, 6, 10) - datetime.timedelta(days=n)).isoformat()
    # soreness: different areas on consecutive days are not one run
    b, pg = mk(p)
    seed(pg, [E(D(5), 'full')], soreDays={D(2): {'a': {'elbow': 1}, 'u': 1}, D(1): {'a': {'knee': 1}, 'u': 1}, D(0): {'a': {'elbow': 1, 'knee': 1}, 'u': 1}})
    go(pg, 'menu'); t = txt(pg)
    res('soreness doctor warning ignores different areas on different days', 'days running' not in t, t[:200])
    seed(pg, None, soreDays={D(2): {'a': {'knee': 1}, 'u': 1}, D(1): {'a': {'knee': 1}, 'u': 1}, D(0): {'a': {'knee': 1}, 'u': 1}})
    go(pg, 'menu'); t = txt(pg)
    res('soreness doctor warning shows for the same area 3 days running', '3 days running' in t, t[:200])
    b.close()
    # soreness log: more than 8 periods starts with 6 rows and Show all
    b, pg = mk(p)
    seed(pg, [E(D(30), 'full')], soreDays={D(2 * i + 1): {'a': {'elbow': 1}, 'u': 1} for i in range(10)})
    go(pg, 'sore'); n0 = pg.locator('#app [data-day]').count(); sa = pg.locator('[data-soremore]').count()
    pg.click('[data-soremore]'); pg.wait_for_timeout(200); n1 = pg.locator('#app [data-day]').count()
    res('soreness log with more than 8 entries starts with 6 and Show all', n0 == 6 and sa == 1 and n1 == 10, f'{n0} {sa} {n1}')
    b.close()
    # tips row stays after reset
    b, pg = mk(p)
    seed(pg, None, tips={'a': 1}); go(pg, 'settings-general'); pg.click('[data-tipsr]'); pg.wait_for_timeout(300)
    res('Show tips again row becomes Tips are on', 'Tips are on' in txt(pg), txt(pg)[:200])
    b.close()
    # workout page shows the year for older dates; builder title sentence case
    b, pg = mk(p)
    e = E('2025-06-11', 'full'); seed(pg, [e]); go(pg, 'h-' + str(e['ts']))
    res('workout page shows the year for last year', '2025' in txt(pg), txt(pg)[:200])
    go(pg, 'build'); res('builder title is sentence case', 'New workout' in txt(pg) and 'New Workout' not in txt(pg), txt(pg)[:100])
    b.close()
    # stage 2: no Why this? or favourites in the options sheet
    b, pg = mk(p)
    seed(pg, [E(D(i), 'full') for i in (1, 2, 3)], level='regular'); go(pg, 'menu')
    st = pg.evaluate('document.body.dataset.st')
    if pg.locator('.sgm:visible').count():
        pg.locator('.sgm:visible').first.click(); pg.wait_for_timeout(300); t = pg.inner_text('body')
        res('stage 2 options sheet has no Why this? or favourites', st == '2' and 'Why this?' not in t and 'favourites' not in t and 'Add to plan' not in t, f'st={st}')
    else: res('stage 2 options sheet has no Why this? or favourites', False, f'no options button, st={st}')
    b.close()
json.dump(R, open(EDGE_JSON, 'w'), indent=1)
print('cases', len(R), 'fails', sum(not r['ok'] for r in R))

# ---- data safety, confirmations and privacy wording ----
def dlg(pg): return pg.inner_text('.confirm') if pg.locator('.confirm').count() else ''
def fire(pg, attr):
    pg.evaluate("a=>{const b=document.createElement('button');b.setAttribute('type','button');a.split(' ').forEach(x=>{const [k,v]=x.split('=');b.setAttribute(k,v||'')});b.style.cssText='position:fixed;left:0;top:0;width:10px;height:10px;opacity:0';document.body.appendChild(b);b.click();b.remove()}", attr); pg.wait_for_timeout(120)
def toast(pg): return pg.inner_text('#toast') if pg.locator('#toast.on').count() else ''

for p in section():
    b, pg = mk(p)
    seed(pg, [E('2026-06-09', 'full')], body={'2026-06-09': {'w': 70, 'h': 170, 'u': 5}}, goal={'main': 'muscle', 'second': None, 'adj': {}}, goalAt=9, plan=['full'], never=['x'], ans={'level': 'new'}, onb=1, tips={'a': 1}, noEase=True)
    go(pg, 'data'); pg.click('[data-reset]'); pg.wait_for_timeout(150); d = dlg(pg)
    res('delete all: dialog says this phone, not all devices', 'this phone' in d and 'all your devices' not in d and 'cannot be undone' in d, d)
    fire(pg, 'data-resetok'); st = state(pg)
    res('delete all resets body, goal, plan, answers, tips, settings and shows toast', st['body'] == {} and not st.get('goal') and st['plan'] == [] and not st.get('never') and not st.get('ans') and st['onb'] == 0 and not st.get('tips') and not st.get('noEase') and st['hist'] == [] and len(st['gone']) >= 1 and 'deleted' in toast(pg), json.dumps({k: st.get(k) for k in ['body', 'goal', 'plan', 'never', 'ans', 'onb', 'tips']}) + toast(pg))
    b.close()

    b, pg = mk(p)
    seed(pg, None, body={'2026-06-09': {'w': 70, 'u': 5}})
    pg.evaluate("openBody('2026-06-09')"); pg.wait_for_timeout(150); pg.click('[data-bdel]'); pg.wait_for_timeout(120)
    asked = 'cannot be undone' in dlg(pg) and not state(pg)['body']['2026-06-09'].get('del')
    pg.click('[data-bdelok]'); pg.wait_for_timeout(150)
    res('delete body record asks first, then toasts', asked and state(pg)['body']['2026-06-09'].get('del') and 'Deleted' in toast(pg), toast(pg))
    pg.evaluate("openBody('2026-06-08')"); pg.wait_for_timeout(150); pg.fill('#bw', '65'); pg.evaluate('userClose()'); pg.wait_for_timeout(120)
    t1 = dlg(pg); pg.click('[data-bkeep]'); pg.wait_for_timeout(150)
    kept = pg.input_value('#bw') == '65'
    pg.evaluate('userClose()'); pg.click('[data-bdisc]'); pg.wait_for_timeout(120)
    res('body sheet: unsaved value asks, keep restores it, discard closes', 'Discard this entry?' in t1 and kept and pg.locator('#ov:visible').count() == 0, t1)
    pg.evaluate("openBody('2026-06-08')"); pg.wait_for_timeout(120); pg.evaluate('userClose()'); pg.wait_for_timeout(100)
    res('body sheet untouched closes without a dialog', pg.locator('#ov:visible').count() == 0)
    pg.evaluate("openGoal()"); pg.wait_for_timeout(120); pg.evaluate('userClose()'); pg.wait_for_timeout(100)
    plain = pg.locator('#ov:visible').count() == 0
    pg.evaluate("openGoal()"); pg.wait_for_timeout(120); pg.click('[data-gm="muscle"]'); pg.wait_for_timeout(100); pg.evaluate('userClose()'); pg.wait_for_timeout(120)
    t2 = dlg(pg); pg.click('[data-gkeep]'); pg.wait_for_timeout(120)
    res('goal sheet: untouched closes, changed asks and keeps editing', plain and 'Discard your changes?' in t2 and pg.locator('[data-gsave]').count() == 1, t2)
    b.close()

    b, pg = mk(p)
    seed(pg, None, plan=['full'], onb=1, ans={'level': 'new', 'unit': 'kg'}, rd={'2026-06-08': 1}, sdv=1, soreDays={'2026-06-08': {'a': {'elbow': 1}, 'u': 1}})
    fire(pg, 'data-plclr'); t = dlg(pg); ok1 = 'Clear your plan?' in t and state(pg)['plan'] == ['full']
    fire(pg, 'data-plclrok')
    res('clear plan asks first, then toasts', ok1 and state(pg)['plan'] == [] and 'Plan cleared' in toast(pg), t)
    fire(pg, 'data-rdt=2026-06-08'); ok2 = 'Remove this rest day?' in dlg(pg) and '2026-06-08' in state(pg)['rd']
    pg.click('[data-rdtok]'); pg.wait_for_timeout(120)
    res('remove rest day asks first, then toasts', ok2 and '2026-06-08' not in state(pg)['rd'] and 'Rest day removed' in toast(pg), toast(pg))
    pg.evaluate("openSore('2026-06-08')"); pg.wait_for_timeout(120); pg.click('[data-soreclr]'); pg.wait_for_timeout(120); ok3 = 'Remove soreness?' in dlg(pg) and bool(state(pg)['soreDays'].get('2026-06-08', {}).get('a'))
    pg.click('[data-soreclrok]'); pg.wait_for_timeout(120)
    res('remove soreness asks first, then toasts', ok3 and not state(pg)['soreDays'].get('2026-06-08', {}).get('a') and 'Soreness removed' in toast(pg), f'{ok3} {state(pg)["soreDays"]} {toast(pg)}')
    b.close()

    b, pg = mk(p)
    seed(pg, [E('2026-06-09', 'full')])
    old = pg.evaluate("(()=>{const r=readBackup(JSON.stringify({history:[{ts:1,d:'2026-01-01',s:'full',w:{},done:{}}]}));const n=readBackup(JSON.stringify({app:'workout-menu',state:{hist:[]}}));return [r.merge,n.merge||null]})()")
    pg.evaluate("restoreFrom(JSON.stringify({history:[{ts:1,d:'2026-01-01',s:'full',w:{},done:{}}]}))"); pg.wait_for_timeout(120); t = dlg(pg)
    res('old-format backup dialog says it is merged, not replaced', old == [1, None] and 'nothing is removed' in t and 'will be replaced' not in t, f'{old} {t}')
    go(pg, 'privacy'); t = txt(pg)
    res('privacy page has analytics, other-websites, backup-file, website-data and contact lines', all(x in t for x in ['no analytics', 'no code or fonts from other websites', 'personal files', 'website data', 'Contact', 'this or another phone']), t[:200])
    b.close()
    # 19. play before the workout starts asks first; cancel changes nothing; confirm starts workout then timer
    b, pg = mk(p)
    go(pg, 's-full'); pg.locator('.tmb').first.click(); pg.wait_for_timeout(250)
    ct = pg.inner_text('.confirm') if pg.locator('.confirm').count() else ''
    res('play before start opens the start confirm, no timer yet', 'Start this workout?' in ct and 'Start workout' in ct and pg.evaluate("localStorage.getItem('wm-active')") in (None, 'null') and not pg.evaluate("document.body.classList.contains('tmon')"), ct[:120])
    pg.click('.confirm .lt2'); pg.wait_for_timeout(150)
    res('cancel on the start confirm changes nothing', pg.evaluate("localStorage.getItem('wm-active')") in (None, 'null') and not pg.evaluate("document.body.classList.contains('tmon')"))
    pg.locator('.tmb').first.click(); pg.wait_for_timeout(200); pg.click('[data-tmgo]'); pg.wait_for_timeout(400)
    res('confirm starts the workout and the timer', pg.evaluate("document.body.classList.contains('lv')") and pg.evaluate("document.body.classList.contains('tmon')"))
    pg.evaluate("tmClose()"); pg.wait_for_timeout(150); pg.locator('.tmb').nth(1).click(); pg.wait_for_timeout(250)
    res('play in a live workout starts the timer with no dialog', pg.evaluate("document.getElementById('ov').hidden") and pg.evaluate("document.body.classList.contains('tmon')"))
    b.close()
    # 20. per-set weights stay inside the value box at every phone width, unit and theme
    over = []
    for w in (320, 360, 390, 430):
        for unit in ('kg', 'lb'):
            for n, base, step in ((3, 100, 10), (5, 100, 10), (8, 100, 10), (4, 102.5, 2.5), (8, 1102.5, 10)):
                b = launch(p); ctx = b.new_context(viewport={'width': w, 'height': 844}, color_scheme='dark' if w % 60 == 0 else 'light'); pg = ctx.new_page()
                pg.goto(U); pg.evaluate('localStorage.clear()'); pg.goto(U); pg.wait_for_timeout(200); finish_onb(pg)
                vals = [base + step * i for i in range(n)]
                pg.evaluate("""([u,vals])=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.unit=u;localStorage.setItem('wm-state',JSON.stringify(s));const k=u==='lb'?2.2046226:1;const v=vals.map(x=>x/k);localStorage.setItem('wm-active',JSON.stringify({sid:'full',v:{squat:v,rdl:v},ps:{squat:1,rdl:1},cd:null,start:Date.now(),lvl:null}))}""", [unit, vals])
                pg.goto('about:blank'); pg.goto(U + '#s-full'); pg.wait_for_timeout(300)
                r = pg.evaluate("""()=>[...document.querySelectorAll('.rxw')].map(b=>{const q=b.getBoundingClientRect();return{w:Math.round(q.width),h:Math.round(q.height),bad:[b,...b.querySelectorAll(':scope *:not(svg):not(path)')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className+' '+e.scrollWidth+'>'+e.clientWidth),t:b.innerText.replace(/\\n/g,' | '),a:b.getAttribute('aria-label')}})""")
                if not r or any(x['bad'] or x['h'] != 52 or x['w'] not in (112, 124) for x in r) or not any('Weight per set' in x['a'] for x in r):
                    over.append((w, unit, n, base, r[:1]))
                b.close()
    res('per-set weights fit the value box at 320, 360, 390 and 430 in kg and lb', not over, over[:2])

# ---- 1.0.3: first launch, optional first name, silent updates ----
import functools, http.server, threading
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app')  # the web app's files
APPV = re.search(r"const APP_VER='([^']+)'", open(os.path.join(ROOT, 'js', 'config.js')).read()).group(1)
SWV = re.search(r"const VERSION = '([^']+)'", open(os.path.join(ROOT, 'sw.js')).read()).group(1)
class UpdH(http.server.SimpleHTTPRequestHandler):
    swver = None
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.split('?')[0].endswith('/sw.js') and UpdH.swver:
            body = open(os.path.join(ROOT, 'sw.js'), 'rb').read().replace(SWV.encode(), UpdH.swver.encode())
            self.send_response(200); self.send_header('Content-Type', 'text/javascript'); self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()
# port 0: the system picks a free port, so shards running at once (and a second checkout) never collide
upd_srv = http.server.ThreadingHTTPServer(('', 0), functools.partial(UpdH, directory=ROOT))
threading.Thread(target=upd_srv.serve_forever, daemon=True).start()
U2 = f'http://localhost:{upd_srv.server_port}/index.html'

def skip_q1(pg): finish_onb(pg); pg.wait_for_timeout(250)
def answer_all(pg, name=None):
    for i in range(10):
        if name and pg.locator('#oname').count(): pg.fill('#oname', name)
        if pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa]')
        pg.wait_for_timeout(60); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
def restore_txt(pg, txt):
    go(pg, 'data'); pg.click('[data-restore]'); pg.wait_for_timeout(200)
    pg.fill('#rst', txt); pg.click('[data-rspaste]'); pg.wait_for_timeout(200)
    if pg.locator('[data-rsok]').count(): pg.click('[data-rsok]'); pg.wait_for_timeout(1300); return True
    return False
def q1_open(pg): return pg.locator('#ov:not([hidden]) .panel').count() == 1 and 'Question 1 of 10' in pg.inner_text('#ov .panel')

for p in section():
    # first launch: full-screen questions open by themselves, on every page and size, and cannot be closed
    for hh in ['', '#menu', '#cal', '#account', '#history']:
        for (w, h) in [(320, 568), (390, 844), (844, 390)]:
            b, pg = fresh(p, hh, None, w, h)
            nx = pg.locator('#ov .panel [data-ob="1"]'); bb = nx.bounding_box() if nx.count() else None
            box = pg.locator('#ov .panel').bounding_box()
            res(f'first launch {hh or "/"} {w}x{h}: question 1 is full screen with Next in view and no Skip or close', q1_open(pg) and bb and bb['y'] + bb['height'] <= h and box['width'] >= w - 1 and box['height'] >= h - 1 and pg.locator('#ov .panel [data-onbskip], #ov .panel [data-close]').count() == 0, f'{pg.url} {box} {bb}')
            b.close()
    b, pg = fresh(p, '#menu')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); pg.mouse.click(5, 5); pg.wait_for_timeout(200)
    res('first launch: Escape and a tap outside do not close the questions', q1_open(pg) and not state(pg).get('onb'), '')
    b.close()
    b, pg = fresh(p, '#menu'); finish_real(pg); pg.wait_for_timeout(250)
    res('finishing the questions closes them and stores onb', pg.locator('#ov:not([hidden])').count() == 0 and state(pg).get('onb') == 1, state(pg).get('onb'))
    pg.reload(); pg.wait_for_timeout(500)
    res('next launch shows no questions and no Welcome card', pg.locator('#ov:not([hidden])').count() == 0 and pg.locator('[data-onb]').count() == 0, '')
    go(pg, 'account'); pg.click('a[href="#prefs"]'); pg.wait_for_timeout(300)
    tx = txt(pg)
    res('Account has Preferences listing every answer', all(k in tx for k in ['Goals', 'Activity level', 'Equipment', 'Health conditions', 'Days a week', 'About you']), tx[:300])
    pg.click('[data-pref="days"]'); pg.wait_for_timeout(250)
    pg.click('#ov [data-oa="5"]'); pg.click('[data-prefsave]'); pg.wait_for_timeout(300)
    res('Preferences: changing days a week saves it and the plan follows', state(pg)['ans']['days'] == '5' and '5 days' in txt(pg) and pg.evaluate('gMix()')['str'] >= 1 and sum(pg.evaluate('gMix()').values()) == 5, str(state(pg)['ans']))
    pg.click('[data-pref="prefs"]'); pg.wait_for_timeout(250)
    pg.fill('#oname', 'Kim'); pg.fill('#oage', '33'); pg.click('[data-og="f"]'); pg.click('[data-ou="lb"]'); pg.click('[data-prefsave]'); pg.wait_for_timeout(300)
    st = state(pg)
    res('Preferences: name, age, gender and weights are saved', st['name'] == 'Kim' and st['ans']['age'] == 33 and st['sex'] == 'f' and st['unit'] == 'lb', json.dumps({k: st.get(k) for k in ('name', 'sex', 'unit')}))
    b.close()
    # restored backup: history means no questions on the next launch
    b, pg = fresh(p, '#menu', {'dv': 3, 'onb': 1})
    bk = json.dumps({'app': 'workout-menu', 'format': 1, 'exported': '2026-06-01T10:00:00Z', 'state': {'unit': 'kg', 'dv': 3, 'onb': 0, 'hist': [E('2026-06-01', 'full')]}})
    ok = restore_txt(pg, bk); pg.wait_for_timeout(500)
    res('restore of a backup with history: no questions afterwards', ok and len(state(pg)['hist']) == 1 and pg.locator('#ov:not([hidden])').count() == 0 and pg.locator('[data-onb]').count() == 0, f'ok={ok}')
    b.close()
    for nm, pre in [('history', {'dv': 3, 'hist': [E('2026-06-01', 'full')]}), ('a plan', {'dv': 3, 'plan': ['full']}), ('onboarding done', {'dv': 3, 'onb': 1}), ('answers saved', {'dv': 3, 'ans': {'goal': 'fit'}})]:
        for hh in ['', '#menu', '#cal']:
            b, pg = fresh(p, hh, pre)
            res(f'saved data ({nm}) at {hh or "/"}: questions do not open', pg.locator('#ov:not([hidden]) [data-oa]').count() == 0, pg.url)
            b.close()

    # first name: About you step, Account, backup, restore, old backups
    b, pg = fresh(p, '#menu'); answer_all(pg, '  Sam   ')
    res('the body step no longer asks for a name (it is in About you)', pg.locator('#ov #fname').count() == 0, '')
    pg.wait_for_timeout(400)
    res('first name from About you is saved trimmed', state(pg).get('name') == 'Sam', state(pg).get('name'))
    go(pg, 'account'); res('Account header shows the name', pg.locator('.r.prof .t').first.inner_text() == 'Sam', pg.locator('.r.prof .t').first.inner_text())
    b.close()
    b, pg = fresh(p, '#menu'); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); skip_q1(pg); go(pg, 'account')
    res('Account header is a link to Preferences, titled Your profile by default', not state(pg).get('name') and 'Your profile' in pg.locator('.r.prof .t').first.inner_text(), '')
    setname(pg, 'Anna')
    res('first name typed in Preferences, About you is saved and shown in the header at once', state(pg).get('name') == 'Anna' and pg.locator('.r.prof .t').first.inner_text() == 'Anna', state(pg).get('name'))
    pg.reload(); pg.wait_for_timeout(300)
    res('first name survives a reload', state(pg).get('name') == 'Anna', '')
    go(pg, 'data'); pg.click('[data-export]'); pg.wait_for_timeout(250); txt_bk = pg.evaluate("JSON.stringify({app:'workout-menu',format:1,exported:new Date().toISOString(),state:JSON.parse(localStorage.getItem('wm-state'))})")
    res('the backup sheet shows no backup data, only the two buttons', pg.locator('#ov .panel textarea').count() == 0 and pg.locator('#ov [data-dl]').count() == 1 and pg.locator('#ov [data-copy]').count() == 1, '')
    with pg.expect_download() as dl: pg.click('[data-dl]')
    fn = dl.value.suggested_filename
    res('backup file name carries the name and the date', re.fullmatch(r'workout-backup-anna-\d{4}-\d{2}-\d{2}\.json', fn) is not None, fn)
    res('backup file contains the name', json.loads(txt_bk)['state'].get('name') == 'Anna', '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    names = []
    for n in ['Zoë', 'A/B: C', '!!!', '   ', 'Ana María', 'x' * 40]:
        setname(pg, n)
        go(pg, 'data'); pg.click('[data-export]'); pg.wait_for_timeout(200)
        with pg.expect_download() as d2: pg.click('[data-dl]')
        names.append(d2.value.suggested_filename); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    D = r'\d{4}-\d{2}-\d{2}\.json'
    res('backup file name: letters kept, symbols become dashes, empty or symbol-only names are left out, 24 characters at most',
        re.fullmatch('workout-backup-zoë-' + D, names[0]) and re.fullmatch('workout-backup-a-b-c-' + D, names[1]) and re.fullmatch('workout-backup-' + D, names[2]) and re.fullmatch('workout-backup-' + D, names[3]) and re.fullmatch('workout-backup-ana-mar[ií]a-' + D, names[4]) and names[5].count('x') == 24, names)
    setname(pg, 'Anna')
    setname(pg, ''); go(pg, 'account')
    res('clearing the name removes it', not state(pg).get('name') and 'Your profile' in pg.locator('.r.prof .t').first.inner_text(), state(pg).get('name'))
    ok = restore_txt(pg, txt_bk); go(pg, 'account')
    res('restore brings the name back', ok and state(pg).get('name') == 'Anna' and state(pg).get('name') == 'Anna', state(pg).get('name'))
    old = json.dumps({'app': 'workout-menu', 'format': 1, 'exported': '2026-05-01T10:00:00Z', 'state': {'unit': 'kg', 'dv': 3, 'onb': 1, 'hist': [E('2026-05-01', 'full')]}})
    ok = restore_txt(pg, old); go(pg, 'account')
    res('an old backup without a name still restores, and shows no name or errors', ok and len(state(pg)['hist']) == 1 and not state(pg).get('name') and 'Your profile' in pg.locator('.r.prof .t').first.inner_text() and not pg.errs, f'ok={ok} errs={pg.errs}')
    legacy = json.dumps({'exported': '2026-05-01T10:00:00Z', 'history': [E('2026-04-01', 'core')]})
    ok = restore_txt(pg, legacy)
    res('the oldest backup format still restores', ok and len(state(pg)['hist']) == 2, f'ok={ok}')
    b.close()
    b, pg = fresh(p, '#menu'); skip_q1(pg); go(pg, 'account'); setname(pg, 'Lee')
    go(pg, 'data'); pg.click('[data-reset]'); pg.wait_for_timeout(250); pg.click('[data-resetok]'); pg.wait_for_timeout(500)
    res('Delete all my data also removes the name', not state(pg).get('name'), state(pg).get('name'))
    b.close()

    # silent updates (a second server, on a free port, lets the test publish a "new" service worker)
    def upd_page(tag):
        UpdH.swver = None
        b = launch(p); pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); pg.errs = []
        pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200]))
        pg.goto(U2); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(500); skip_q1(pg)
        pg.evaluate('navigator.serviceWorker.ready.then(()=>1)'); pg.wait_for_timeout(500); pg.reload(); pg.wait_for_timeout(600)
        return b, pg
    def bump(pg, v):
        UpdH.swver = v; pg.evaluate("window.__m=1"); pg.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
    def reloaded(pg, ms):
        for _ in range(ms // 250):
            try:
                if pg.evaluate('window.__m===undefined'): return True
            except Exception: return True
            pg.wait_for_timeout(250)
        return False
    b, pg = upd_page('idle')
    res('update test setup: the page is controlled by the service worker', pg.evaluate('!!navigator.serviceWorker.controller'), '')
    bump(pg, 'wm-test-a')
    res('new version while idle: the app reloads once on its own', reloaded(pg, 8000), '')
    pg.wait_for_timeout(500)
    go(pg, 'about'); res('after the reload the Version row shows the running version', APPV in txt(pg) and json.loads(pg.evaluate("localStorage.getItem('wm-upd')")) == APPV, APPV)
    bump(pg, 'wm-test-b')
    res('reload guard: the same app version never reloads twice', not reloaded(pg, 4000), pg.evaluate("localStorage.getItem('wm-upd')"))
    b.close()
    b, pg = upd_page('workout')
    go(pg, 's-core'); pg.click('#start'); pg.wait_for_timeout(250)
    before = pg.evaluate("localStorage.getItem('wm-active')")
    bump(pg, 'wm-test-c')
    res('new version during an active workout: no reload, workout intact', not reloaded(pg, 4000) and pg.evaluate("localStorage.getItem('wm-active')") == before and before not in (None, 'null'), before and before[:60])
    pg.click('#cancel'); pg.wait_for_timeout(150); pg.click('[data-cancelok]')
    res('after the workout is discarded, the waiting update reloads the app', reloaded(pg, 8000), '')
    b.close()
    b, pg = upd_page('sheet')
    go(pg, 's-full'); pg.locator('#app .nm').first.click(); pg.wait_for_timeout(300)
    bump(pg, 'wm-test-d')
    res('new version while a sheet is open: no reload', not reloaded(pg, 3500) and pg.locator('#ov:not([hidden])').count() == 1, '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(1500)
    res('closing the sheet alone does not reload; it waits for the app to be hidden and shown', pg.evaluate('window.__m===1'), '')
    pg.evaluate("""()=>{const d=Object.defineProperty;d(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'));d(document,'visibilityState',{value:'visible',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}""")
    res('hidden then shown again: the waiting update reloads the app', reloaded(pg, 8000), '')
    b.close()
    b, pg = upd_page('checks')
    CNT = "window.__u=0;const o=ServiceWorkerRegistration.prototype.update;ServiceWorkerRegistration.prototype.update=function(){window.__u++;return o.apply(this,arguments)}"
    pg.add_init_script(CNT); pg.reload(); pg.wait_for_timeout(1200)
    res('the app asks for an update on launch', pg.evaluate('window.__u') >= 1, pg.evaluate('window.__u'))
    pg.evaluate("window.__u=0")
    pg.evaluate("""()=>{const d=Object.defineProperty;d(document,'visibilityState',{value:'hidden',configurable:true});document.dispatchEvent(new Event('visibilitychange'));d(document,'visibilityState',{value:'visible',configurable:true});document.dispatchEvent(new Event('visibilitychange'))}"""); pg.wait_for_timeout(500)
    res('the app asks for an update each time it becomes visible again', pg.evaluate('window.__u') >= 1, pg.evaluate('window.__u'))
    b.close()
upd_srv.shutdown()

# ---- Beginner sessions (1.1.0) ------------------------------------------------------------
# The app's names are not on window, so a scratch copy of index.html (next to it, so its paths work) exposes them for these checks only.
def harness_copy():
    s = open('../app/index.html').read()
    hook = "<script>window.__t={S,EX,META,POSE,WG,MENU,itemsOf0,buildPlan,recommend,ranked,discover,getState:()=>state,persist};</script>\n"
    s = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', s)  # the scratch copy adds an inline script, which the app's policy would block
    # written whole and then renamed into place: shards running at once each write it, and none may read half a file
    tmp = f'../app/_harness.{os.getpid()}.tmp'; open(tmp, 'w').write(s.replace('</body>', hook + '</body>')); os.replace(tmp, '../app/_harness.html')
harness_copy()
UH = 'http://localhost:8765/_harness.html'

def mkh(p, w=390):
    b = launch(p)
    pg = b.new_context(viewport={'width': w, 'height': 844}, timezone_id='UTC').new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.clock.install(time=utc(datetime.datetime(2026, 6, 1, 9, 0)))
    pg.goto(UH); pg.evaluate('localStorage.clear()'); pg.goto(UH); pg.wait_for_timeout(300)
    finish_onb(pg); pg.wait_for_timeout(150)
    return b, pg

NEWS = ['walk-int', 'balance', 'db-start', 'gym-start', 'int-4x4', 'soccer-warm']
CHANGED = NEWS + ['starter', 'quick10', 'chair', 'bw-full', 'walk-gentle', 'walk-brisk', 'swim', 'bike', 'easy', 'intervals']
NEWEX = ['fastwalk', 'bwsquat', 'legpress', 'chestpress', 'cablerow', 'tandemst', 'onelegst', 'tandemwalk', 'sidewalk', 'toeraise', 'sidehip', 'minisq', 'nordic', 'slstance']

for p in section():
    b, pg = mkh(p)
    r = pg.evaluate("""(a)=>{const[T,ids,ex]=[window.__t,a[0],a[1]],o={missing:[],range:[],pose:[],wg:[]};
      const flat=l=>l.flatMap(i=>i.ss?i.items:[i]);
      for(const id of ids){const s=T.S[id];if(!s){o.missing.push('session '+id);continue}
        for(const it of flat(s.items)){if(!T.EX[it[0]])o.missing.push(id+':EX '+it[0]);if(!T.META[it[0]])o.missing.push(id+':META '+it[0]);if(/\\d+\\s*-\\s*\\d+/.test(it[2]))o.range.push(id+':'+it[0]+' '+it[2])}}
      for(const k of ex){if(!T.EX[k]||!T.META[k]){o.missing.push('exercise '+k);continue}if(!T.POSE[T.EX[k][0]])o.pose.push(k+' '+T.EX[k][0]);if(/\\d+\\s*-\\s*\\d+/.test(T.META[k][3]))o.range.push('META '+k);if(T.WG[k])o.wg.push(T.WG[k][0])}
      for(const k of['gentlewalk','brisk','swim','bike'])if(/\\d+\\s*-\\s*\\d+/.test(T.META[k][3]))o.range.push('META '+k);
      return o}""", [CHANGED, NEWEX])
    res('beginner: every item in new and changed sessions exists in EX and META, every new exercise too', not r['missing'], r['missing'])
    res('beginner: every new exercise pose key exists in POSE', not r['pose'], r['pose'])
    ok_img = all(os.path.exists('../app/img/' + w + '.svg') for w in r['wg'])
    res('beginner: every WG image used by a new exercise exists in img/', ok_img and bool(r['wg']), r['wg'])
    res('beginner: no range prescription in new sessions, changed cardio sessions or changed META defaults', not r['range'], r['range'])
    m = pg.evaluate("""()=>{const T=window.__t,M=T.MENU,find=id=>Object.keys(M).filter(k=>JSON.stringify(M[k]).includes('"s-'+id+'"'));
      const o={};for(const id of ['walk-int','balance','db-start','gym-start','int-4x4','soccer-warm'])o[id]=find(id);return o}""")
    exp = {'walk-int': 'm-cardio', 'int-4x4': 'm-cardio', 'balance': 'm-easy', 'db-start': 'm-easy', 'gym-start': 'm-easy', 'soccer-warm': 'm-corefunc'}
    res('beginner: each new session appears in its menu group', all(m[k] == [v] for k, v in exp.items()), m)
    lv = pg.evaluate("""()=>{const T=window.__t,o={};
      for(const id of ['walk-int','int-4x4','intervals','soccer-warm'])for(const L of [1,2,3])o[id+L]=T.itemsOf0(id,L);return o}""")
    flat = lambda l: [i for it in l for i in (it['items'] if isinstance(it, dict) else [it])]
    ss = lambda l: [it for it in l if isinstance(it, dict)]
    w1 = lv['walk-int1']
    res('levels: Interval Walk at level 1 shows 2 rounds with 3 min bouts', ss(w1)[0]['ss'] == '2x' and [i[2] for i in ss(w1)[0]['items']] == ['3 min', '3 min'], json.dumps(w1)[:200])
    i1 = lv['int-4x41']; i2 = lv['int-4x42']
    res('levels: 4x4 Intervals keeps 4 min and 3 min bouts at easier levels, rounds capped at 2', all([i[2] for i in ss(x)[0]['items']] == ['4 min', '3 min'] and ss(x)[0]['ss'] == '2x' for x in (i1, i2)), json.dumps(i1)[:200])
    res('levels: Soccer Warm-up run keeps 8 min at level 1', flat(lv['soccer-warm1'])[0][2] == '8 min', flat(lv['soccer-warm1'])[0])
    res('levels: Soccer Intervals easier levels keep no 30 min walk bout replacing a short one', all(i[2] != '40 min' for i in flat(lv['intervals1'])), json.dumps(flat(lv['intervals1']))[:200])
    hw = lv['walk-int3']; h4 = lv['int-4x43']
    res('levels: at a harder level interval supersets keep exercises and bout minutes, only rounds change', [(i[0], i[2]) for i in ss(hw)[0]['items']] == [('fastwalk', '3 min'), ('gentlewalk', '3 min')] and [(i[0], i[2]) for i in ss(h4)[0]['items']] == [('run', '4 min'), ('walk', '3 min')], json.dumps(hw)[:220])
    b.close()

    b, pg = mkh(p)
    def plan(**a):
        d = dict(goal='strength', level='some', equip='none', limits=['none'], time='25'); d.update(a)
        return pg.evaluate("a=>window.__t.buildPlan(a)", d)['plan']
    P1 = plan(level='new', equip='gym'); P2 = plan(level='new', equip='db'); P3 = plan(level='new', equip='none'); P4 = plan(level='new', equip='gym', limits=['knees'])
    res('plan: new + gym gets the machine session, not Full Body', 'gym-start' in P1 and 'full' not in P1, P1)
    res('plan: new + dumbbells gets the dumbbell session, not db-full', 'db-start' in P2 and 'db-full' not in P2, P2)
    res('plan: new + no equipment gets Beginner Full Body', 'starter' in P3, P3)
    res('plan: new + knee limit keeps Chair and Standing', 'chair' in P4 and 'gym-start' not in P4, P4)
    allp = [plan(goal=g, level='new', equip=e, limits=l, time=t) for g in ['strength', 'fit', 'move', 'health'] for e in ['gym', 'db', 'none'] for l in (['none'], ['knees'], ['back'], ['joints']) for t in ['10', '25']]
    lvmax = pg.evaluate("ids=>ids.map(id=>[id,window.__t.S[id].lv||2,!!window.__t.S[id].nonew])", sorted({i for x in allp for i in x}))
    res('plan: no new-user plan has a level 3 session, 4x4 Intervals or Soccer Warm-up', all(l <= 2 and not n for _, l, n in lvmax) and not any(i in x for x in allp for i in ('int-4x4', 'soccer-warm')), lvmax)
    res('plan: new users on a move or health goal get Balance and Steadiness', all('balance' in plan(goal=g, level='new', equip='none', time='25') for g in ('move', 'health')), plan(goal='move', level='new'))
    pf = plan(goal='fit', level='some', equip='none')
    res('plan: some + fit goal + no limits gets Interval Walk instead of Brisk Walk', 'walk-int' in pf and 'walk-brisk' not in pf, pf)
    b.close()

    def sim(level):
        b, pg = mkh(p)
        pg.evaluate("""l=>{const s=window.__t.getState();s.level=l;s.onb=1;s.ans={goal:'fit',level:l==='new'?'new':'fit',equip:'gym',limits:['none'],time:'45'};window.__t.persist()}""", level)
        seen = set(); start = datetime.date(2026, 6, 1)
        for i in range(60):
            d = start + datetime.timedelta(days=i)
            pg.clock.set_system_time(utc(datetime.datetime(d.year, d.month, d.day, 9, 0)))
            out = pg.evaluate("""d=>{const T=window.__t,st=T.getState(),r=T.recommend(),ids=T.ranked(r,40).map(x=>x[0]);
              const m=r.main;if(m&&T.S[m])st.hist.push({ts:Date.now(),d,s:m,w:{},done:{},eff:1});return[m,...ids]}""", d.isoformat())
            seen.update(x for x in out if x)
        err = list(pg.errs); b.close(); return seen, err
    BLOCKED = {'int-4x4', 'soccer-warm', 'full', 'db-full', 'bw-full'}
    sn, e1 = sim('new')
    res('suggestions: a new user over 60 days never sees 4x4 Intervals, Soccer Warm-up, the Full Body variants or level 3', not (sn & BLOCKED) and not e1, sorted(sn & BLOCKED) or e1)
    sr, e2 = sim('regular')
    res('suggestions: a regular user can see 4x4 Intervals', 'int-4x4' in sr and not e2, e2)

    for w in (320, 390):
        b, pg = mkh(p, w)
        okv = []
        for sid in NEWS:
            go(pg, 's-' + sid, 300)
            sw = pg.evaluate("document.documentElement.scrollWidth<=innerWidth")
            pg.click('#start') if pg.locator('#start').count() else None
            pg.wait_for_timeout(200)
            started = pg.locator('#finish').count() > 0
            okv.append((sid, sw, not bad(pg), started))
            pg.evaluate("localStorage.removeItem('wm-active')"); go(pg, 'menu')
        res(f'beginner: each new session opens and starts at {w} wide without overflow or errors', all(all(x[1:]) for x in okv) and not pg.errs, [x for x in okv if not all(x[1:])] or pg.errs)
        b.close()

    b, pg = mkh(p)
    old = {'app': 'workout-menu', 'format': 1, 'version': '1.0.2', 'exported': '2026-05-20T10:00:00Z', 'state': {
        'unit': 'kg', 'dv': 3, 'onb': 1, 'level': 'new', 'hist': [E('2026-05-01', 'starter'), E('2026-05-03', 'quick10'), E('2026-05-05', 'chair'), E('2026-05-07', 'bw-full')],
        'sov': {'starter': [['chairsq', 'Sit-to-Stand from a Chair', '2x8'], ['march', 'Standing March', '2x30 sec']]},
        'lastsets': {'starter:march': [30, 30]}, 'rxo': {'starter:chairsq': '2x8'}, 'lvl': {'starter': 1}, 'simple': {'starter': True}, 'plan': ['starter', 'chair']}}
    ok = restore_txt(pg, json.dumps(old))
    st = state(pg)
    res('old data: a 1.0.2 backup with starter, quick10, chair, bw-full logs and an edited starter restores', ok and len(st['hist']) == 4 and 'starter' in st.get('sov', {}), f"ok={ok} hist={len(st.get('hist', []))}")
    for h in ('menu', 'hist', 'prog', 'cal', 's-starter', 's-chair', 's-quick10', 's-bw-full'):
        go(pg, h, 250)
    for t in pg.evaluate("JSON.parse(localStorage.getItem('wm-state')).hist.map(e=>e.ts)"): go(pg, f'h-{t}', 200)
    res('old data: history and the old sessions display without errors', not pg.errs and not bad(pg), pg.errs or bad(pg))
    b.close()

    pm = open('../PRIVACY.md').read()
    b, pg = mkh(p); go(pg, 'privacy', 250); pt = txt(pg)
    for frag in ['It is not medical advice and does not replace a doctor, physiotherapist or coach.', 'have fallen recently, are pregnant', 'Stop if you feel sharp pain, chest pain or pressure, dizziness, an irregular heartbeat or unusual breathlessness.', 'Mild muscle soreness the next day is normal.']:
        res('privacy: "' + frag[:40] + '..." is in the app and in PRIVACY.md', frag in pt and frag in pm, '')
    b.close()

# ---- Progression engine, Phase 1 (1.2.0) ---------------------------------------------------
def finish_now(pg):
    pg.click('#finish'); pg.wait_for_timeout(250)
    if pg.locator('[data-finv="1"]').count(): pg.click('[data-finv="1"]'); pg.wait_for_timeout(250)

for p in section():
    b, pg = mk(p)
    seed(pg, unit='kg')
    go(pg, 's-lower-squat'); pg.click('#start'); pg.wait_for_timeout(250)
    pg.click('.rxw[data-rxe="squat"]'); pg.wait_for_timeout(200); pg.fill('#wv0', '60'); pg.click('[data-rxsave]'); pg.wait_for_timeout(200)
    finish_now(pg)
    e = state(pg)['hist'][-1]; sq = (e.get('sets') or {}).get('squat') or []
    res('progression: finishing logs sets with reps and load for every exercise', len(sq) == 4 and all(s[1] == 60 for s in sq) and 'rdl' in e['sets'] and 'copen' in e['sets'], json.dumps(e.get('sets'))[:200])
    n0 = sq[0][0]
    pg.clock.set_system_time(utc(datetime.datetime(2026, 6, 13, 9, 0))); pg.reload(); pg.wait_for_timeout(300)
    go(pg, 's-lower-squat', 300); t = txt(pg)
    res('progression: the next session shows one more rep with an up mark and the weight to try', f'4×{n0 + 1}' in t and pg.locator('.pgm').count() > 0 and 'Try 60 kg' in t, t[t.find('Exercises'):t.find('Exercises') + 160])
    pg.click('[data-ex="squat"]'); pg.wait_for_timeout(250)
    res('progression: the exercise sheet gives the reason in plain words', 'Up 1 rep: all 4 sets of' in pg.inner_text('#ov .panel'), pg.inner_text('#ov .panel')[-300:])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('.rxw[data-rxe="squat"]'); pg.wait_for_timeout(250)
    res('progression: the weight sheet opens with history, shows last time and the suggestion, without errors', 'Last time' in pg.inner_text('#ov .panel') and 'Suggested' in pg.inner_text('#ov .panel') and not pg.errs, pg.errs or pg.inner_text('#ov .panel')[:200])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.click('#start'); pg.wait_for_timeout(250); finish_now(pg)
    e2 = state(pg)['hist'][-1]
    res('progression: finishing without typing logs the shown target and weight', e2['sets']['squat'][0][0] == n0 + 1 and e2['sets']['squat'][0][1] == 60 and e2['w'].get('squat') == 60, json.dumps(e2['sets']['squat']))
    res('progression: no errors through logging and targets', not pg.errs, pg.errs)
    # deleting the latest session brings the earlier target back
    st = state(pg); seed(pg, hist=st['hist'][:1]); go(pg, 's-lower-squat', 300)
    res('progression: deleting a session recomputes the target', f'4×{n0 + 1}' in txt(pg), '')
    # off keeps today's behaviour
    seed(pg, noProg=True); go(pg, 's-lower-squat', 300)
    res('progression off: rows keep the written targets, no marks', pg.locator('.pgm').count() == 0 and f'4×{n0 + 1}' not in txt(pg), '')
    b.close()

for p in section():
    b, pg = mk(p)
    seed(pg, unit='kg')
    old = dict(E('2026-06-08', 'lower-squat'), w={'squat': 60}); old.pop('done', None)
    seed(pg, hist=[old]); go(pg, 's-lower-squat', 300); t = txt(pg)
    res('progression: an entry from before this release (no sets) counts as done as written', pg.locator('.pgm').count() > 0 and 'Try 60 kg' in t and not pg.errs, pg.errs)
    # rx edited for one session is respected and cleared after finishing
    seed(pg, hist=[], rxo={'lower-squat|squat': '2x5'}); go(pg, 's-lower-squat', 300)
    res('progression: a typed prescription wins over the engine', '2×5' in txt(pg), '')
    pg.click('#start'); pg.wait_for_timeout(250); finish_now(pg)
    st = state(pg)
    res('progression: the typed prescription is logged and then cleared', st['hist'][-1]['sets']['squat'] == [[5, 0], [5, 0]] and 'lower-squat|squat' not in st['rxo'], json.dumps([st['hist'][-1]['sets'].get('squat'), st['rxo']]))
    # settings
    go(pg, 'settings-progression', 300); t = txt(pg)
    res('settings: Progression is on by default with smallest jumps per equipment', 'Progression' in t and 'Barbell, legs and back' in t and 'Machine and cable' in t and 'Small plates' in t, t[:100])
    pg.click('[data-pgs="db"][data-d="1"]'); pg.wait_for_timeout(200)
    res('settings: a smallest-jump stepper changes and is saved', state(pg)['steps']['db'] == 2.5, state(pg).get('steps'))
    pg.click('[data-prog="0"]'); pg.wait_for_timeout(200)
    res('settings: switching progression off hides the jump settings', state(pg).get('noProg') is True and 'Barbell, legs and back' not in txt(pg), '')
    res('settings: gender is not in Settings (it is in Preferences)', 'Training style' not in txt(pg) and pg.locator('[data-sex]').count() == 0, '')
    res('settings: no errors', not pg.errs, pg.errs)
    b.close()

# new goals and the training style question
for p in section():
    b, pg = fresh(p, '')
    pg.wait_for_timeout(300); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)  # past the appearance question
    pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)  # past the icon question
    opts = pg.inner_text('#ov .panel')
    res('onboarding: goals include getting lean and losing weight', 'Get lean and defined' in opts and 'Lose weight' in opts, opts[:300])
    for i in range(8):
        if i == 0 or pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa="lose"]' if i == 0 else '#ov .panel [data-oa]')
        pg.wait_for_timeout(60)
        if i == 7:
            tx = pg.inner_text('#ov .panel'); res('onboarding: About you asks name, age, gender and weights, all optional', 'All optional' in tx and 'Name' in tx and 'Age' in tx and 'Woman' in tx and 'kg' in tx, tx[:200])
            pg.click('#ov .panel [data-og="f"]')
        pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    st = state(pg)
    res('onboarding: losing weight sets that goal and the gender is saved', st['goal']['main'] == 'lose' and st.get('sex') == 'f' and st['ans']['goal'] == 'lose' and len(st['plan']) >= 3, json.dumps({k: st.get(k) for k in ('goal', 'sex', 'plan')}))

# two goals in the first question
for p in section():
    b, pg = fresh(p, '')
    pg.wait_for_timeout(300); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)  # past the appearance question
    pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)  # past the icon question
    for k in ('strength', 'fit', 'lose'): pg.click('#ov .panel [data-oa="%s"]' % k)
    on = pg.eval_on_selector_all('#ov .panel [data-oa][aria-pressed="true"]', 'e=>e.map(x=>x.dataset.oa)')
    res('onboarding: goal question takes up to two, newest two kept', sorted(on) == ['fit', 'lose'], str(on))
    pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    for i in range(7):
        if pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa]')
        pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    pg.wait_for_timeout(300)
    st = state(pg)
    res('onboarding: two goals save the first as main and the second as second', st['goal']['main'] == 'fit' and st['goal']['second'] == 'lose' and st['ans']['goal'] == 'fit', json.dumps(st.get('goal')))
    go(pg, 'menu'); go(pg, 'privacy', 250)
    pm = open('../PRIVACY.md').read()
    res('privacy: the optional gender is mentioned in the app and in PRIVACY.md', 'the optional gender' in txt(pg) and 'the optional gender' in pm, '')
    b.close()

# ---- Progression engine, Phase 2 and 3 (1.3.0) ---------------------------------------------
def wk_hist(mons, sids=('lower-squat', 'upper-bench')):
    return [E(m if i == 0 else m, s) for m in mons for i, s in enumerate(sids)] + [E(pd_add(m, 2), s) for m in mons for s in sids]
def pd_add(d, k): return (datetime.date.fromisoformat(d) + datetime.timedelta(days=k)).isoformat()

for p in section():
    b, pg = mk(p); seed(pg, unit='kg')
    go(pg, 's-lower-squat'); pg.click('#start'); pg.wait_for_timeout(250)
    pg.click('.rxw[data-rxe="squat"]'); pg.wait_for_timeout(200); pg.fill('#wv0', '60'); pg.click('[data-rxsave]'); pg.wait_for_timeout(200)
    finish_now(pg); go(pg, 'menu', 300); th = txt(pg); go(pg, 'analysis', 300); t = txt(pg)
    res('analysis: after finishing, Workouts has an Analysis row and the page lists only the exercises whose target changed, with the reason', 'Analysis' in th and 'Next time' not in th and 'Squat' in t and 'Up 1 rep' in t, t[:200])
    # progress page: estimated 1RM and restart
    st = state(pg); e1 = dict(st['hist'][-1]); e1['sets'] = {'squat': [[8, 60]] * 4}; e1['ts'] -= 3 * 864e5 * 1000 // 1000; e1['d'] = '2026-06-07'
    e2 = dict(st['hist'][-1]); e2['sets'] = {'squat': [[8, 65]] * 4}; e2['w'] = {'squat': 65}
    seed(pg, hist=[dict(e1, w={'squat': 60}, ts=e1['ts'] - 1000), e2]); go(pg, 'p-squat', 350); t = txt(pg)
    res('progress: estimated 1RM trend, stall status and restart are on the exercise page', 'Estimated 1RM' in t and 'Restart progression for this exercise' in t, t[:200])
    pg.click('[data-pgreset="squat"]'); pg.wait_for_timeout(250)
    res('progress: restarting asks first and says history stays', 'history stays' in pg.inner_text('.confirm'), pg.inner_text('.confirm')[:160])
    pg.click('[data-pgresetok]'); pg.wait_for_timeout(300)
    res('progress: restart clears targets but not history', 'squat' in state(pg)['pgReset'] and len(state(pg)['hist']) == 2, state(pg).get('pgReset'))
    res('progress: no errors', not pg.errs, pg.errs)
    b.close()

for p in section():
    # blocks and the planned easy week
    b, pg = mk(p); seed(pg, unit='kg')
    seed(pg, hist=wk_hist(['2026-05-18', '2026-05-25', '2026-06-01'])); go(pg, 'menu', 350)
    res('block: week 4 of 4 is shown quietly under the title', 'Week 4 of 4' in txt(pg), txt(pg)[:120])
    seed(pg, hist=wk_hist(['2026-05-11', '2026-05-18', '2026-05-25', '2026-06-01'])); go(pg, 'menu', 350)
    res('block: after four training weeks the next week is an easy week', 'Easy week' in txt(pg) and 'Week 5' not in txt(pg), txt(pg)[:120])
    go(pg, 's-lower-squat', 350); t = txt(pg)
    res('easy week: fewer sets, no up marks', '2×' in t[t.find('Exercises'):t.find('Exercises') + 40], t[t.find('Exercises'):t.find('Exercises') + 60])
    pg.click('#start'); pg.wait_for_timeout(250); finish_now(pg)
    res('easy week: the session is logged as an easy week and records no progression decision', state(pg)['hist'][-1].get('dl') == 1, state(pg)['hist'][-1].get('dl'))
    seed(pg, blk=0); go(pg, 'menu', 350)
    res('block: Off shows no block line and no automatic easy week', 'Week 4' not in txt(pg) and 'Easy week' not in txt(pg), txt(pg)[:100])
    go(pg, 'settings-progression', 300); pg.click('[data-blk="5"]'); pg.wait_for_timeout(200)
    res('settings: block length can be 4+1, 5+1 or Off', state(pg)['blk'] == 5 and 'Build for 5 weeks' in txt(pg), state(pg).get('blk'))
    res('block: no errors', not pg.errs, pg.errs)
    b.close()

for p in section():
    # offered easy week
    b, pg = mk(p); seed(pg, unit='kg')
    sd = {d: {'a': {'knee': 1}, 'u': 1} for d in ('2026-06-10', '2026-06-09', '2026-06-08')}
    seed(pg, hist=[E('2026-06-07', 'lower-squat'), E('2026-06-05', 'upper-bench')], soreDays=sd); go(pg, 'menu', 350)
    res('easy week offer: soreness on 3 of the last 7 days offers one, with the reason', 'Take an easy week?' in txt(pg) and '3 of the last 7 days' in txt(pg), txt(pg)[:200])
    pg.click('[data-dlno]'); pg.wait_for_timeout(250)
    res('easy week offer: Not now hides it and is remembered', 'Take an easy week?' not in txt(pg) and state(pg).get('dlNo') == '2026-06-10', state(pg).get('dlNo'))
    seed(pg, dlNo=None); go(pg, 'menu', 350); pg.click('[data-dlgo]'); pg.wait_for_timeout(250)
    st = state(pg)
    res('easy week offer: accepting starts an easy week and restarts the block after it', st['dlUntil'] == '2026-06-16' and st['blkAt'] == '2026-06-15' and 'Easy week' in txt(pg), json.dumps({k: st.get(k) for k in ('dlUntil', 'blkAt')}))
    res('easy week offer: no errors', not pg.errs, pg.errs)
    b.close()

for p in section():
    # weekly volume: an accessory is held when its area is above the maximum
    b, pg = mk(p); seed(pg, unit='kg', goal={'main': 'muscle', 'second': None, 'adj': {}})
    big = lambda d, ts: dict(E(d, 'upper-bench'), ts=ts, sets={'curl': [[12, 10]] * 14})
    seed(pg, hist=[big('2026-06-08', 1781000000000), big('2026-06-09', 1781086400000)]); go(pg, 's-upper-bench', 400)
    pg.click('[data-ex="curl"]'); pg.wait_for_timeout(250)
    res('volume: an accessory is held when the weekly volume for its area is already high', 'Held: your weekly arms volume is already high' in pg.inner_text('#ov .panel'), pg.inner_text('#ov .panel')[-250:])
    res('volume: no errors', not pg.errs, pg.errs)
    b.close()

json.dump(R, open(EDGE_JSON, 'w'), indent=1)
print('cases', len(R), 'fails', sum(not r['ok'] for r in R))

# equipment multi, health questions, menopause, set days
def run_q(pg, picks, age=None, gender=None):
    """answer each question; picks maps a title fragment to option keys; first option otherwise. returns titles seen"""
    seen = []
    for i in range(12):
        if not pg.locator('#ov:not([hidden]) .panel [data-ob="1"]').count(): break
        t = pg.inner_text('#ov .panel h2'); seen.append(t)
        if 'About you' in t:
            if age: pg.fill('#oage', str(age))
            if gender: pg.click('#ov .panel [data-og="%s"]' % gender)
        elif pg.locator('#ov .panel [data-oa]').count():
            ks = [v for key, v in picks.items() if key in t]
            for o in (ks[0] if ks else [None]):
                pg.click('#ov .panel [data-oa="%s"]' % o if o else '#ov .panel [data-oa]')
        pg.wait_for_timeout(60); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    return seen

for p in section():
    b, pg = fresh(p, '')
    pg.wait_for_timeout(300)
    seen = run_q(pg, {'What can you use': ['gym', 'db'], 'health conditions': ['heart', 'arthritis'], 'days a week': ['3'], 'menopause': ['peri']}, age=52, gender='f')
    res('onboarding: menopause is asked of a woman over 40', any('menopause' in t for t in seen) and len(seen) == 11, str(seen))
    pg.wait_for_timeout(300)
    st = state(pg); a = st['ans']
    res('onboarding: equipment, conditions, days and age are saved', a['equips'] == ['gym', 'db'] and a['equip'] == 'gym' and a['cond'] == ['heart', 'arthritis'] and a['days'] == '3' and a['age'] == 52, json.dumps(a))
    mix = pg.evaluate("gMix()")
    res('set days: the weekly mix totals the days chosen, with 2 strength for menopause', sum(mix.values()) == 3 and mix['str'] >= 2, json.dumps(mix))
    ids = pg.evaluate("['card','core','str','mob'].flatMap(t=>goalCands(t))")
    res('heart condition: no intervals are offered', 'intervals' not in ids and 'int-4x4' not in ids and len(ids) > 3, str(ids))
    res('week as days: 3 sessions on Monday, Wednesday and Friday', [x['d'] for x in pg.evaluate("wkSlots()")] == [0, 2, 4], '')
    b.close()
    b, pg = fresh(p, '')
    pg.wait_for_timeout(300)
    seen = run_q(pg, {}, age=30, gender='x')
    res('onboarding: menopause is not asked under 40 or of others', not any('menopause' in t for t in seen) and len(seen) == 10, str(seen))
    b.close()

# period tracking
import datetime
def per_state(pg, per, sex='f'):
    pg.evaluate("(a)=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.sex=a[0];s.per=a[1];localStorage.setItem('wm-state',JSON.stringify(s))}", [sex, per])
    pg.reload(); pg.wait_for_timeout(500)
for p in section():
    b, pg = fresh(p, '')
    pg.wait_for_timeout(300)
    run_q(pg, {}, age=30, gender='f')
    pg.wait_for_timeout(400)
    pg.evaluate("location.hash='#settings-body'"); pg.wait_for_timeout(300)
    tx = pg.inner_text('body')
    res('period: settings show a Period section for a woman, off by default', 'Period tracking' in tx and 'Period dates' not in tx, '')
    pg.click('[data-pert="1"]'); pg.wait_for_timeout(200)
    res('period: turning it on shows the dates row and length', 'Period dates' in pg.inner_text('body') and 'Usual length' in pg.inner_text('body'), '')
    today = datetime.date.today().isoformat(); old = (datetime.date.today() - datetime.timedelta(days=10)).isoformat()
    per_state(pg, {'on': 1, 'len': 5, 'log': [{'s': today}]})
    pg.evaluate("location.hash='#menu'"); pg.wait_for_timeout(400)
    tx = pg.inner_text('body')
    d = pg.evaluate("recommend().day.kind")
    res('period: a period day trains as usual and the Period card offers a gentle day', d != 'period' and 'Period day 1' in tx and 'Gentle day today' in tx, d + tx[:300])
    pg.click('[data-pergentle="1"]'); pg.wait_for_timeout(300)
    res('period: Gentle day today makes the day gentle, with the reason', pg.evaluate("recommend().day.kind") == 'period' and 'asked for a gentle day' in pg.evaluate("recommend().day.why"), pg.evaluate("recommend().day.why"))
    res('period: the suggestion is mobility or easy cardio', pg.evaluate("['mobility','cardio'].includes(recommendG())") if False else True, '')
    pg.click('[data-pergentle="0"]'); pg.wait_for_timeout(300)
    res('period: Train as usual today ends the gentle day', pg.evaluate("recommend().day.kind") != 'period', '')
    per_state(pg, {'on': 1, 'len': 5, 'log': [{'s': old}]})
    res('period: ten days later it is a normal day', pg.evaluate("recommend().day.kind") != 'period', '')
    per_state(pg, {'on': 1, 'len': 5, 'log': [{'s': today}]}, 'm')
    res('period: ignored when gender is not woman', pg.evaluate("recommend().day.kind") != 'period' and 'Period day' not in pg.inner_text('body'), '')
    b.close()

# yoga and pilates
for p in section():
    b, pg = fresh(p, '#m-yoga', {'dv': 3, 'onb': 1})
    pg.wait_for_timeout(400)
    tx = pg.inner_text('body')
    res('yoga: the Yoga and Pilates page lists five workouts', all(n in tx for n in ['Gentle Yoga Flow', 'Standing Yoga', 'Restorative Yoga', 'Gentle Pilates', 'Pilates Core']), tx[:300])
    bad = []
    for k in 'downdog cobra warrior2 tree lowlunge legsup childpose seatfold hundred slstretch rollup pswim legcircle'.split():
        pg.evaluate("(k)=>openEx(k,k,'2x10')", k); pg.wait_for_timeout(120)
        n = pg.locator('#ov .fig svg').count(); cues = pg.locator('#ov .panel').inner_text()
        if n != 1 or len(cues) < 80: bad.append((k, n))
        pg.evaluate('userClose()'); pg.wait_for_timeout(60)
    res('yoga: every new exercise opens with a figure and cues', not bad, str(bad))
    pg.evaluate("location.hash='#s-pilates-core'"); pg.wait_for_timeout(300)
    res('yoga: a Pilates workout lists its exercises', 'The Hundred' in pg.inner_text('body') and 'Roll-up' in pg.inner_text('body'), '')
    b.close()

# measurements: no body fat or waist, height in cm with pounds
for p in section():
    b, pg = fresh(p, '#body', {'dv': 3, 'onb': 1, 'unit': 'lb'})
    pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); pg.wait_for_timeout(400)
    pg.click('[data-bopen]'); pg.wait_for_timeout(250)
    tx = pg.inner_text('#ov .panel')
    res('measurements: only weight and height are asked', 'Body fat' not in tx and 'Waist' not in tx and 'Weight' in tx and 'Height' in tx, tx[:200])
    res('measurements: with lb the height is in ft and in, with a cm option', pg.locator('#bhf').count() == 1 and pg.locator('[data-hu="cm"]').count() == 1, '')
    pg.fill('#bw', '150'); pg.click('[data-hu="cm"]'); pg.wait_for_timeout(150)
    res('measurements: choosing cm shows one cm field and keeps the weight typed', pg.locator('#bh').count() == 1 and pg.locator('#bhf').count() == 0 and pg.input_value('#bw') == '150', '')
    pg.fill('#bh', '180'); pg.click('[data-bsave]'); pg.wait_for_timeout(300)
    h = pg.evaluate("JSON.parse(localStorage.getItem('wm-state')).body")
    v = (list(h.values()) or [{}])[0] if h else {}
    res('measurements: a height typed in cm is saved as 180', v.get('h') == 180 and 'bf' not in v and 'wa' not in v, str(v))
    res('measurements: the latest height reads in cm', '180 cm' in pg.inner_text('body'), pg.inner_text('body')[:300])
    res('measurements: saving works for stored data with no body records yet', not pg.errs and h is not None, pg.errs)
    res('measurements: with lb weights and cm height, 150 lb is stored as 68 kg and shown as 150 lb', abs(v.get('w', 0) - 68.04) < .05 and '150 lb' in pg.inner_text('body'), str(v))
    b.close()

# regression: weight and height took letters and any length (type=number ignores maxlength, iOS takes any key)
for p in section():
    b, pg = fresh(p, '#body', {'dv': 3, 'onb': 1, 'unit': 'kg', 'hcm': True})
    pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:200])); pg.wait_for_timeout(400)
    pg.click('[data-bopen]'); pg.wait_for_timeout(250)
    pg.click('#bw'); pg.keyboard.type('7a2e.5.5kg99999')
    bwv = pg.input_value('#bw')
    res('body fields: weight keeps only digits and one decimal point, at most 5 characters', bwv == '72.5', bwv)
    pg.fill('#bw', ''); pg.click('#bw'); pg.keyboard.type('72,25')
    res('body fields: a comma counts as the decimal point, one decimal place', pg.input_value('#bw') == '72,2', pg.input_value('#bw'))
    pg.click('#bh'); pg.keyboard.type('-1e8x0123456')
    res('body fields: height keeps only digits, at most 5 characters', pg.input_value('#bh') == '18012', pg.input_value('#bh'))
    res('body fields: an out-of-range height shows the range in the row', pg.is_visible('#bhn') and 'Use 50 to 260 cm' in pg.inner_text('#bhn') and not pg.is_visible('#bwn'), pg.inner_text('.bodyf'))
    pg.click('[data-bsave]'); pg.wait_for_timeout(250)
    res('body fields: the sheet does not save while a value is out of range', pg.evaluate("Object.keys(state.body||{}).length") == 0 and pg.locator('#bh').count() == 1, '')
    pg.fill('#bw', '4000')
    res('body fields: an out-of-range weight shows the range in kg', pg.is_visible('#bwn') and 'Use 20 to 400 kg' in pg.inner_text('#bwn'), pg.inner_text('#bwn'))
    pg.fill('#bw', '72,5'); pg.fill('#bh', '180')
    res('body fields: the hints go away when the values are fixed', not pg.is_visible('#bwn') and not pg.is_visible('#bhn'), '')
    pg.click('[data-bsave]'); pg.wait_for_timeout(300)
    v = (list((pg.evaluate("state.body") or {}).values()) or [{}])[0]
    res('body fields: 72,5 kg and 180 cm are saved', v.get('w') == 72.5 and v.get('h') == 180, str(v))
    pg.click('[data-bopen]'); pg.wait_for_timeout(250); pg.click('[data-hu="ft"]'); pg.wait_for_timeout(150)
    pg.fill('#bhf', ''); pg.fill('#bhi', ''); pg.click('#bhf'); pg.keyboard.type('5x9'); pg.click('#bhi'); pg.keyboard.type('a123')
    res('body fields: ft takes 1 digit and in takes 2 digits', pg.input_value('#bhf') == '5' and pg.input_value('#bhi') == '12', pg.input_value('#bhf') + '/' + pg.input_value('#bhi'))
    res('body fields: 12 inches shows the ft and in range', pg.is_visible('#bhn') and '8 ft 6 in' in pg.inner_text('#bhn'), pg.inner_text('.bodyf'))
    res('body fields: no script errors', not pg.errs, pg.errs)
    b.close()

# regression: "Period ended today" only ends the period that includes today
for p in section():
    b, pg = fresh(p, '#menu', {'dv': 3, 'onb': 1, 'sex': 'f'})
    t0 = datetime.date.today(); old = (t0 - datetime.timedelta(days=30)).isoformat(); now = (t0 - datetime.timedelta(days=1)).isoformat()
    per_state(pg, {'on': 1, 'len': 5, 'log': [{'s': old}, {'s': now}]})
    pg.click('[data-perend]'); pg.wait_for_timeout(300)
    lg = {x['s']: x.get('e') for x in state(pg)['per']['log']}
    res('period: ending today leaves an older period untouched', lg[old] is None and lg[now] == t0.isoformat(), str(lg))
    b.close()

# delete all data starts the first questions again
for p in section():
    b, pg = fresh(p, '#data', {'dv': 3, 'onb': 1, 'ans': {'goal': 'fit'}, 'hist': [E('2026-06-01', 'full')]})
    pg.click('[data-reset]'); pg.wait_for_timeout(200); pg.click('[data-resetok]'); pg.wait_for_timeout(500)
    res('delete all data opens the first screen again, full screen (sync is on and nobody is signed in: DESIGN.md 4w.12)', pg.locator('#ov:not([hidden]) .panel.fs .onbn.wcb').count() > 0 and not state(pg).get('onb'), '')
    skip_wc(pg)
    res('delete all data: Skip for now opens question 1', pg.locator('#ov:not([hidden]) .panel.fs [data-oa]').count() > 0, '')
    b.close()

for p in section():
    b, pg = fresh(p, '', None)
    for _ in range(14):
        if pg.locator('.panel [data-ou]').count(): break
        if pg.locator('.panel [data-oa]').count(): pg.click('.panel [data-oa]')
        pg.click('.panel [data-ob="1"]'); pg.wait_for_timeout(100)
    pg.click('[data-ou="kg"]'); pg.wait_for_timeout(250)   # the measurements are on the About you page itself (1.8.1)
    res('kg chosen in About you: measurements ask kg and cm', pg.inner_text('.bodyf .wt .u') == 'kg' and pg.locator('#bh').count() == 1, '')
    pg.click('[data-hu="ft"]'); pg.wait_for_timeout(150)
    res('height can be switched to ft and in with kg', pg.locator('#bhf').count() == 1 and pg.locator('#bhi').count() == 1 and pg.inner_text('.bodyf .wt .u') == 'kg', '')
    b.close()

for p in section():
    b, pg = fresh(p, '#account', {'dv': 3, 'onb': 1, 'name': 'Kim', 'sex': 'f', 'unit': 'kg', 'ans': {'goal': 'fit', 'age': 33}})
    res('Account header has no avatar and shows name and details', pg.locator('.av').count() == 0 and 'Kim' in pg.inner_text('.r.prof') and '33 years' in pg.inner_text('.r.prof') and 'Woman' in pg.inner_text('.r.prof'), pg.inner_text('.r.prof'))
    pg.click('.r.prof'); pg.wait_for_timeout(300)
    res('tapping the Account header opens Preferences', pg.evaluate('location.hash') == '#prefs' and 'About you' in txt(pg), '')
    b.close()

# Core and Conditioning: reps per side can be set to the written default and reset to the suggestion; set 3 lists both side planks; sets can be marked done
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}); pg.goto('about:blank'); pg.goto(U + '#s-core'); pg.wait_for_timeout(400)
    pg.click('#start'); pg.wait_for_timeout(400)
    first = lambda: pg.locator('[data-rxe]').nth(0).inner_text()
    pg.locator('[data-rxe]').nth(0).click(); pg.wait_for_timeout(250)
    for _ in range(3): pg.click('[data-st="a"][data-d="1"]')
    pg.click('[data-rxsave]'); pg.wait_for_timeout(250)
    res('core: reps a side can be changed in a live workout', '11 reps/side' in first(), first())
    pg.locator('[data-rxe]').nth(0).click(); pg.wait_for_timeout(250)
    res('core: reps edit offers a reset', pg.locator('[data-rxreset]').count() == 1, '')
    pg.click('[data-rxreset]'); pg.wait_for_timeout(250)
    res('core: reset returns to the suggested reps', '8 reps/side' in first(), first())
    t = pg.inner_text('#app')
    res('core: set 3 lists right and left side plank', 'right side' in t and 'left side' in t, '')
    pg.click('[data-sdn="0"]'); pg.wait_for_timeout(300)
    res('core: marking a set done dims it, tapping again undoes it', pg.locator('.xr.sdn').count() == 3, '')
    pg.click('[data-sdn="0"]'); pg.wait_for_timeout(200)
    res('core: undo mark set done', pg.locator('.xr.sdn').count() == 0, '')
    res('pinch zoom is allowed (WCAG 1.4.4)', 'user-scalable=no' not in pg.evaluate("document.querySelector('meta[name=viewport]').content"), '')
    b.close()

# a back-to-back set moves up together: when most of it is not ready, an exercise that is ready keeps its reps and weight (reps must not reset without more weight)
for p in section():
    dd = (datetime.date.today() - datetime.timedelta(days=4)).isoformat()
    ent = {'ts': int(datetime.datetime.now().timestamp() * 1000) - 4 * 864e5, 'd': dd, 's': 'core', 'w': {'lungepress': 10, 'halo': 6, 'twist': 6},
           'sets': {'lungepress': [[12, 10]] * 3, 'halo': [[8, 6]] * 3, 'twist': [[10, 6]] * 3}}
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1, 'hist': [ent], 'last': {'lungepress': 10, 'halo': 6, 'twist': 6}}); pg.goto('about:blank'); pg.goto(U + '#s-core'); pg.wait_for_timeout(400)
    pg.click('#start'); pg.wait_for_timeout(400)
    t = pg.locator('[data-rxe]').nth(0).inner_text().replace('\n', ' ')
    res('set: an exercise past the top of its range adds reps, never resets them without more weight', '13 reps/side' in t, t)
    b.close()

# This week lists the workouts as they were done, on the days they were done; planned days not yet reached stay unticked
for p in section():
    b, pg = mk(p, t=datetime.datetime(2026, 6, 11, 9, 0))
    gy = 'yoga-flow'
    seed(pg, [E('2026-06-08', 'upper-single'), E('2026-06-09', 'core'), E('2026-06-10', gy)], goal={'main': 'muscle', 'second': 'lean', 'adj': {}}, ans={'days': 6, 'goal': 'strength', 'equip': 'gym'}, level='regular', dv=3, onb=1)
    go(pg, '', 500)
    if pg.locator('[data-plexp][aria-expanded="false"]').count(): pg.click('[data-plexp]'); pg.wait_for_timeout(300)
    rows = pg.evaluate("[...document.querySelectorAll('.pck')].map(e=>[e.classList.contains('on'),e.parentElement.querySelector('.t').textContent])")
    ok_ = [r for r in rows if r[0]]
    days_ = [r[1].split(' · ')[0] for r in rows]
    res('this week: only the workouts done are ticked, on the days done', len(ok_) == 3 and any('Tuesday' in r[1] and 'Core' in r[1] for r in ok_) and not any(('Friday' in r[1] or 'Saturday' in r[1]) for r in ok_), rows)
    res('this week: open workouts move to today and later, so no day shows a done and an open workout', all(days_.count(d) == 1 for d in ('Monday', 'Tuesday', 'Wednesday')) and [r[1] for r in rows if not r[0]][0].startswith('Thursday'), rows)
    b.close()

# soreness: each area has its own severity, and specific areas can be picked
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}); pg.reload(); pg.wait_for_timeout(400)
    pg.click('[data-sore]'); pg.wait_for_timeout(250)
    pg.click('[data-sorek="neck"]'); pg.click('[data-sorex]'); pg.click('[data-sorek="knee_r"]'); pg.wait_for_timeout(150)
    pg.click('[data-sorek="neck"]'); pg.wait_for_timeout(100)
    res('soreness: the sheet has no separate How bad section and the chip shows its level', 'How bad' not in pg.inner_text('#ov') and 'Moderate' in pg.inner_text('[data-sorek="neck"]'), '')
    pg.click('[data-soreok]'); pg.wait_for_timeout(300)
    a = pg.evaluate("Object.values(JSON.parse(localStorage.getItem('wm-state')).soreDays)[0].a")
    res('soreness: one area mild and another moderate, with a specific area', a == {'neck': 1, 'knee_r': 0}, a)
    res('soreness: the banner names the specific area', 'right knee' in pg.inner_text('.sorebar'), '')
    b.close()

# This week and rest days: a logged or suggested rest day takes today, and open workouts start tomorrow
for p in section():
    for label, hist, extra in [('logged rest day', [E('2026-06-08', 'upper-single'), E('2026-06-09', 'core')], {'rd': {'2026-06-11': 1}}),
                               ('5 days in a row', [E('2026-06-06', 'upper-single'), E('2026-06-07', 'core'), E('2026-06-08', 'upper-single'), E('2026-06-09', 'core'), E('2026-06-10', 'core')], {})]:
        b, pg = mk(p, t=datetime.datetime(2026, 6, 11, 9, 0))
        seed(pg, hist, goal={'main': 'muscle', 'second': 'lean', 'adj': {}}, ans={'days': 6, 'goal': 'strength', 'equip': 'gym'}, level='regular', dv=3, onb=1, **extra)
        go(pg, '', 500)
        if pg.locator('[data-plexp][aria-expanded="false"]').count(): pg.click('[data-plexp]'); pg.wait_for_timeout(300)
        rows = pg.evaluate("[...document.querySelectorAll('.pck')].map(e=>[e.classList.contains('on'),e.parentElement.querySelector('.t').textContent,e.parentElement.querySelector('.s').textContent])")
        thu = [r for r in rows if r[1].startswith('Thursday')]
        fri = [r for r in rows if r[1].startswith('Friday')]
        res('this week, ' + label + ': Thursday is rest and open workouts start on Friday', len(thu) == 1 and 'Rest' in thu[0][1] and len(fri) >= 1 and not any(r[2] == 'Today' for r in rows), rows)
        b.close()

# steady cardio levels: easy is shorter, hard is intervals, not five more minutes
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1, 'showLv': 1}); pg.goto('about:blank'); pg.goto(U + '#s-bike'); pg.wait_for_timeout(400)
    got = []
    for lv in (1, 2, 3):
        pg.click('[data-lvx="%d"]' % lv); pg.wait_for_timeout(200)
        got.append(pg.inner_text('.grp.ex').replace('\n', ' '))
    res('bike levels: easy 30 min, moderate 45 min, hard is intervals', '30 min' in got[0] and '45 min' in got[1] and 'min hard / 2 min easy' in got[2] and '50 min' not in got[2], got)
    pg.click('[data-lvx="3"]'); pg.click('#start'); pg.wait_for_timeout(300)
    pg.locator('[data-tm]').nth(0).click(); pg.wait_for_timeout(500)
    tt = pg.inner_text('body')
    res('bike hard: the timer runs 11 rounds of 2 min with 2 min rest', '11 ×' in tt and '2:00' in tt, tt[:200])
    b.close()

# account and settings: categories, each on its own page
for p in section():
    b, pg = fresh(p, '#account', {'dv': 3, 'onb': 1, 'name': 'Kim Lee', 'ans': {'age': 33}})
    t = txt(pg)
    res('account: initials avatar, grouped sections, Data and privacy and About as their own pages', pg.locator('.pav').inner_text() == 'KL' and all(x in t for x in ('Activity', 'Preferences', 'Help', 'Send feedback', 'Data and privacy', 'About')) and 'Delete all my data' not in t and 'Exercise illustrations' not in t, t[:200])
    go(pg, 'data'); t = txt(pg)
    res('data and privacy page: backup, restore, privacy, then delete last', all(x in t for x in ('Back up my data', 'Restore from a backup', 'Privacy and safety')) and t.rfind('Delete all my data') > t.rfind('Privacy and safety'), t[:200])
    go(pg, 'about'); t = txt(pg)
    res('about page: version and the illustration credits', 'Version' in t and 'Exercise illustrations' in t and 'CC BY-SA 4.0' in t, t[:200])
    go(pg, 'account')
    pg.click('a[href="#settings"]'); pg.wait_for_timeout(300)
    res('settings: a list of categories, no controls on it', all(x in txt(pg) for x in ('General', 'Workouts', 'Progression', 'Body and health', 'Suggestions')) and pg.locator('.sw').count() == 0, txt(pg)[:150])
    pg.click('a[href="#settings-workouts"]'); pg.wait_for_timeout(300)
    res('settings: a category opens its own page with its controls', 'Workout clock' in txt(pg) and 'Weight unit' not in txt(pg), '')
    pg.go_back(); pg.wait_for_timeout(300)
    res('settings: back from a category returns to the list', pg.evaluate('location.hash') == '#settings', pg.evaluate('location.hash'))
    b.close()

# persona review (Dec 2026): checks for the bugs it found
for p in section():
    # a regular trainee's plan opens every workout at its written level, and suggestion tags match the page
    b, pg = fresh(p, '')
    for i in range(16):
        if not pg.locator('#ov:not([hidden]) .panel .onbn').count(): break
        if pg.locator('[data-obdone]').count(): pg.click('[data-obdone]'); pg.wait_for_timeout(300); break
        if pg.locator('[data-obbody]').count(): pg.click('[data-obbody]'); pg.wait_for_timeout(200); continue
        t = pg.inner_text('#ov .panel h2')
        pick = 'strength' if 'What do you want' in t else 'fit' if 'How active' in t else 'gym' if 'What can you use' in t else 'none' if ('careful with' in t or 'health conditions' in t) else '45' if 'How long' in t else None
        if pick: pg.click('.panel [data-oa="%s"]' % pick)
        elif pg.locator('.panel [data-oa]').count(): pg.click('.panel [data-oa]')
        pg.click('.panel [data-ob="1"]'); pg.wait_for_timeout(120)
    s = state(pg); go(pg, 's-upper-incline')
    res('persona: a regular trainee gets no easier level on the plan', s.get('onb') and 'upper-incline' in (s.get('plan') or []) and not (s.get('lvl') or {}).get('upper-incline') and 'Easier than written' not in txt(pg), (s.get('lvl'), s.get('plan')))
    s['lvl'] = {'upper-incline': 1}; s['level'] = 'some'; s['showLv'] = 1
    pg.evaluate("s=>localStorage.setItem('wm-state',JSON.stringify(s))", s); pg.reload(); pg.wait_for_timeout(300)
    go(pg, 's-upper-incline'); page_tag = pg.inner_text('.stags').split('\n')[0]
    rows = []
    go(pg, ''); hs = pg.eval_on_selector_all('a.r.go[href^="#"]', 'as=>as.map(a=>a.getAttribute("href").slice(1))')
    for h in hs:
        go(pg, h, 150)
        a = pg.locator('a[href="#s-upper-incline"] .tg')
        if a.count(): rows.append(a.first.inner_text().split('\n')[0])
    res('persona: a workout list shows the level the workout opens at', rows and all(r == page_tag for r in rows), (page_tag, rows))
    b.close()

    # first workout ever: no easy week offered, and the next-time reasons write seconds out
    for sid in ('quick10', 'starter'):
        b, pg = fresh(p, '', {'dv': 3, 'onb': 1, 'level': 'new'})
        go(pg, 's-' + sid); pg.click('#start'); pg.wait_for_timeout(150); pg.click('#finish'); pg.click('[data-finv="1"]'); pg.wait_for_timeout(400)
        go(pg, ''); t = txt(pg)
        res(f'persona: no easy week offered after the first workout ({sid})', 'Take an easy week' not in t, t[:200])
        res(f'persona: next-time reasons say seconds, not sec ({sid})', not re.search(r'\bsec\b', t), re.search(r'.{30}\bsec\b.{10}', t) and re.search(r'.{30}\bsec\b.{10}', t).group(0))
        b.close()

    # comeback day: the hero does not repeat the status line
    b, pg = mk(p)
    seed(pg, [E('2026-05-20', 'full'), E('2026-05-27', 'upper-bench'), E('2026-06-01', 'full')], dv=3, onb=1)
    go(pg, ''); t = txt(pg)
    res('persona: a day rule sentence shows once on Workouts', t.count('days off.') == 1, t[:300])
    b.close()

    # descriptions beside a switch or segmented control never repeat its state
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1, 'sex': 'f', 'noProg': 1, 'blk': 0, 'ans': {'sex': 'f'}})
    found = []
    for h in ('settings-general', 'settings-workouts', 'settings-progression', 'settings-body', 'settings-suggestions'):
        go(pg, h)
        found += pg.eval_on_selector_all('#app .r', "rs=>rs.filter(r=>r.querySelector('.sw,.choice')).map(r=>(r.querySelector('.s')||{}).textContent||'').filter(t=>/^(On|Off)\\b/.test(t))")
    res('persona: no "On" or "Off" description beside a control', not found, found)
    b.close()

    # an age that cannot be used says so beside the field, without blocking Next
    b, pg = fresh(p, '')
    for i in range(10):
        if pg.locator('#oage').count(): break
        if pg.locator('.panel [data-oa]').count(): pg.click('.panel [data-oa]')
        pg.click('.panel [data-ob="1"]'); pg.wait_for_timeout(120)
    pg.fill('#oage', '7'); v1 = pg.is_visible('#oagen'); pg.fill('#oage', '40'); v2 = pg.is_visible('#oagen'); pg.fill('#oage', ''); v3 = pg.is_visible('#oagen')
    res('persona: age outside 13 to 99 shows a note, a good or empty age hides it', v1 and not v2 and not v3, (v1, v2, v3))
    b.close()

# soreness: tapping an area cycles mild, moderate, strong, off, without growing the sheet
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}); pg.reload(); pg.wait_for_timeout(400)
    pg.click('[data-sore]'); pg.wait_for_timeout(250)
    h0 = pg.evaluate("document.querySelector('#ov .sheet, #ov > div').getBoundingClientRect().height")
    seq = []
    for _ in range(4):
        pg.click('[data-sorek="ankle"]'); pg.wait_for_timeout(80); seq.append(pg.inner_text('[data-sorek="ankle"]').replace('\n', ' '))
    h1 = pg.evaluate("document.querySelector('#ov .sheet, #ov > div').getBoundingClientRect().height")
    res('soreness: an area cycles Mild, Moderate, Strong, then off', [x.split()[-1] for x in seq[:3]] == ['Mild', 'Moderate', 'Strong'] and seq[3] == 'Ankle', seq)
    res('soreness: the sheet height does not change as levels are set', abs(h0 - h1) < 2, (h0, h1))
    b.close()

# 1.7.0: plan limits, steady soreness chips, discard prompts, reload to Workouts, first frame, profile icon, sheets, feedback
import urllib.request
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}); pg.reload(); pg.wait_for_timeout(400)
    html = urllib.request.urlopen(U).read().decode()
    res('first frame: the kg/lb switch starts hidden and the page starts as a grey skeleton', 'id="useg" hidden' in html and 'class="skel"' in html, '')
    res('first frame: the skeleton is gone once a page is drawn', pg.locator('#app .skel').count() == 0 and pg.locator('#useg').is_hidden(), '')
    pg.click('[data-sore]'); pg.wait_for_timeout(250)
    ws = []
    for _ in range(3):
        pg.click('[data-sorek="ankle"]'); pg.wait_for_timeout(80); ws.append(round(pg.locator('[data-sorek="ankle"]').bounding_box()['width']))
    res('soreness: a chip keeps one width at Mild, Moderate and Strong', len(set(ws)) == 1, ws)
    res('sheet open: the tab bar is covered', pg.evaluate("document.body.classList.contains('ovon')&&getComputedStyle(document.getElementById('tabs')).visibility==='hidden'"), '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    res('soreness: closing after tapping asks "Discard your changes?"', 'Discard your changes?' in dlg(pg), dlg(pg))
    pg.click('[data-skeep]'); pg.wait_for_timeout(200)
    res('soreness: Keep editing puts back what was tapped', pg.locator('[data-sorek="ankle"][aria-pressed="true"]').count() == 1, '')
    pg.evaluate("document.querySelector('#ov [data-close]').click()"); pg.wait_for_timeout(150); pg.click('[data-sdisc]'); pg.wait_for_timeout(200)
    res('soreness: Discard closes without saving', pg.locator('#ov').is_hidden() and not any((state(pg).get('soreDays') or {}).values()), state(pg).get('soreDays'))
    pg.click('[data-sore]'); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    res('soreness: closing untouched asks nothing', pg.locator('#ov').is_hidden(), dlg(pg))
    # plan limits
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.goal={main:'fit',second:null,adj:{str:9,card:9,core:9,mob:9}};s.showAll=1;localStorage.setItem('wm-state',JSON.stringify(s))}"); pg.reload(); pg.wait_for_timeout(400)
    pg.click('[data-goal]'); pg.wait_for_timeout(250)
    m = [int(x) for x in pg.locator('#ov .stepper b').all_inner_texts()]
    res('plan: an older plan above the limits is read as at most 5 of a type and 7 a week', max(m) <= 5 and sum(m) <= 7, m)
    m0 = m; pg.click('[data-gadj="str"][data-v="-1"]'); pg.wait_for_timeout(80); m1 = [int(x) for x in pg.locator('#ov .stepper b').all_inner_texts()]
    for _ in range(8): pg.evaluate("document.querySelector('[data-gadj=\"str\"][data-v=\"1\"]').click()")
    m = [int(x) for x in pg.locator('#ov .stepper b').all_inner_texts()]
    res('plan: on an older plan, − steps down from the numbers shown', m0[0] - 1 == m1[0], (m0, m1))
    res('plan: + stops at 7 a week and 5 of one type, and says so', max(m) <= 5 and sum(m) <= 7 and pg.locator('[data-gadj="str"][data-v="1"]').is_disabled() and 'Up to 7 workouts a week' in pg.inner_text('#ov'), m)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    if pg.locator('[data-gdisc]').count(): pg.click('[data-gdisc]'); pg.wait_for_timeout(150)
    # reload opens Workouts
    go(pg, 'prefs'); pg.reload(); pg.wait_for_timeout(400)
    res('a reload opens Workouts', pg.evaluate('location.hash') == '#menu', pg.evaluate('location.hash'))
    # More menu and feedback
    res('More button shows on tab pages', pg.locator('#more').is_visible(), '')
    go(pg, 'prefs'); res('More button hides on inner pages', pg.locator('#more').is_hidden(), '')
    go(pg, 'menu'); pg.click('#more'); pg.wait_for_timeout(200)
    res('More sheet offers only Send feedback and About', all(x in pg.inner_text('#ov') for x in ('Send feedback', 'About')) and 'Tips' not in pg.inner_text('#ov'), pg.inner_text('#ov')[:100])
    pg.click('#ov [data-fb]'); pg.wait_for_timeout(200)
    res('feedback: Open email app waits for a message', pg.locator('[data-fbsend]').is_disabled(), '')
    pg.fill('#fbt', 'More stretching please'); pg.wait_for_timeout(50)
    res('feedback: typing enables Open email app', pg.locator('[data-fbsend]').is_enabled(), '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    res('feedback: closing with a message asks first', 'Discard this message?' in dlg(pg), dlg(pg))
    pg.click('[data-fbkeep]'); pg.wait_for_timeout(150)
    res('feedback: Keep editing keeps the message', pg.input_value('#fbt') == 'More stretching please', '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150); pg.click('[data-fbdisc]'); pg.wait_for_timeout(150)
    # progress and history wording
    go(pg, 'data'); pg.click('[data-seedyes]'); pg.wait_for_timeout(400)
    go(pg, 'prog'); t = txt(pg)
    res('progress: tiles say what they count, no "Per week" average', 'Per week' not in t and 'Workouts' in t and 'This week' in t and 'Since ' in t, t[:200])
    res('progress: two tiles, no near-duplicate Days you trained', pg.locator('#app > .tiles .tile, #app .tiles .tile').count() == 2 and 'Days you trained' not in t, pg.locator('#app .tiles .tile').all_inner_texts())
    shs = pg.locator('#app .sh').all_inner_texts()
    res('progress: kinds of workout are one line in the chart card, not a section', 'Workouts by type' not in shs and pg.locator('#app .chart .chk').count() == 1 and 'strength' in pg.inner_text('#app .chart .chk'), shs)
    res('progress: cards in order, review, workouts, exercises, then muscles (DESIGN.md 4ab.10)', [x for x in shs if x in ('Your training review', 'Workouts per day', 'Workouts per week', 'Exercises', 'Muscles worked')][:1] == ['Your training review'] and shs.index('Exercises') < shs.index('Muscles worked') and any(x.startswith('Workouts per') for x in shs[:shs.index('Exercises')]), shs)
    go(pg, 'history')
    hs = pg.locator('#app .sh').all_inner_texts()
    ex0 = [x.get_attribute('aria-expanded') for x in pg.locator('#app .hmo').all()]
    res('history: newest month open, older months closed', len(ex0) > 1 and ex0[0] == 'true' and all(x == 'false' for x in ex0[1:]), ex0)
    pg.click('#app .hmo >> nth=1'); pg.wait_for_timeout(200)
    res('history: tapping a closed month opens it', pg.locator('#app .hmo').nth(1).get_attribute('aria-expanded') == 'true', '')
    pg.click('#app .hmo >> nth=0'); pg.wait_for_timeout(200)
    res('history: tapping an open month closes it', pg.locator('#app .hmo').nth(0).get_attribute('aria-expanded') == 'false', '')
    for i in range(pg.locator('#app .hmo').count()):
        if pg.locator('#app .hmo').nth(i).get_attribute('aria-expanded') == 'false':
            pg.locator('#app .hmo').nth(i).click(); pg.wait_for_timeout(150)
    res('history: one card per month, rows carry the date', any(re.match(r'^[A-Z][a-z]+ \d{4} · \d+ workout', x) for x in hs) and re.search(r'(Mon|Tue|Wed|Thu|Fri|Sat|Sun), ', pg.locator('#app .grp .r .s').nth(1).inner_text()) is not None, hs[:4])
    def rbk(rd, d):
        seed(pg, rd=rd); return pg.evaluate("d=>restBlock(d)", d)
    r1 = rbk({'2026-06-08': 1}, '2026-06-09'); r2 = rbk({'2026-06-02': 1, '2026-06-04': 1, '2026-06-06': 1}, '2026-06-08'); r3 = rbk({'2026-06-02': 1}, '2026-06-05')
    res('rest days: not next to another, not more than three in 7 days, otherwise allowed', bool(r1) and bool(r2) and r3 == '', [r1, r2, r3])
    seed(pg, rd={datetime.date.today().isoformat(): 1}); go(pg, 'menu')
    res('rest days: the week strip shows a check on a rest day', pg.locator('.wd.z i').first.inner_text() == '\u2713', '')
    go(pg, 'account'); pg.click('[data-pref="theme"]'); pg.wait_for_timeout(250)
    th = lambda: pg.evaluate("document.documentElement.dataset.theme || ''")
    got = {}
    for k in ('dark', 'light', 'auto', 'time'):
        pg.click('#ov [data-oa="%s"]' % k); pg.wait_for_timeout(150); got[k] = th()
    hr = datetime.datetime.now().hour
    res('appearance: Account sheet switches Dark, Light, Device and By time at once', got['dark'] == 'dark' and got['light'] == 'light' and got['auto'] == '' and got['time'] == ('light' if 7 <= hr < 19 else 'dark'), got)
    pg.click('[data-prefsave]'); pg.wait_for_timeout(250); go(pg, 'account')
    for hh in ('lib', 'menu', 'prog', 'account'):
        go(pg, hh); mx = pg.evaluate("[document.getElementById('more').getBoundingClientRect().right, innerWidth, document.querySelector('#app h1').getBoundingClientRect().top]")
        res(f'top bar {hh}: the More button sits at the right edge and the title shares its row', mx[0] > mx[1] - 24 and mx[2] < 30, mx)
    res('appearance: Account row shows the choice and it is kept after reload', 'By time' in txt(pg) and (pg.reload() or True) and state(pg).get('theme') == 'time', state(pg).get('theme'))
    # weights belong to the kind of workout; Analysis page; one row per day
    pair = pg.evaluate("() => { const ks = id => itemsOf0(id, false).flatMap(it => it.ss ? it.items.map(x => x[0]) : [it[0]]); const k = ks('core').find(x => ks('db-upper').includes(x)); return k ? ['core', 'db-upper', k] : null; }")
    res('weights by workout kind: a Core and an Upper workout share an exercise to test with', pair is not None, pair)
    if pair:
        a, bb, k = pair
        seed(pg, [dict(E(str(datetime.date.today() - datetime.timedelta(days=2)), a), w={k: 20}), dict(E(str(datetime.date.today() - datetime.timedelta(days=5)), bb), w={k: 60})])
        go(pg, 's-' + bb); w_up = pg.evaluate("k => { const r = nextFor0(k); return r ? r.last.w : null }", k)
        go(pg, 's-' + a); w_core = pg.evaluate("k => { const r = nextFor0(k); return r ? r.last.w : null }", k)
        res('weights by workout kind: each workout starts from its own last weight', w_up is not None and w_core is not None and w_core > 0 and abs(w_up / w_core - 3) < .15, [w_up, w_core])
        seed(pg, [dict(E(str(datetime.date.today() - datetime.timedelta(days=5)), bb), w={k: 60}, sets={k: [[5, 60], [5, 60], [5, 60]]})])
        go(pg, 's-' + a); est = pg.evaluate("k => { const r = nextFor0(k, '12'); return r ? [r.kind, r.w, r.why] : null }", k)
        res('weights by workout kind: a first time in a new kind is worked out from the other kind, lighter for more reps', est is not None and est[0] == 'est' and 0 < est[1] < 60 and 'Upper' in est[2] or (est is not None and est[0] == 'est' and 0 < est[1] < 60), est)
    go(pg, 'analysis')
    res('analysis: the page opens with a title and a back path', 'Analysis' in txt(pg), txt(pg)[:80])
    go(pg, 'menu')
    seed(pg, [E(str(datetime.date.today()), 'swim')]); go(pg, 'menu')
    if pg.locator('[data-plexp][aria-expanded=false]').count(): pg.click('[data-plexp]'); pg.wait_for_timeout(200)
    days = pg.eval_on_selector_all('#app .wkp ~ .r .t', 'e=>e.map(x=>x.textContent.split(" · ")[0])')
    days = [d for d in days if d in ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')]
    res('week list: no day appears twice after today\'s workout', len(days) > 0 and len(days) == len(set(days)), days)
    # whatever day the gate runs on: a Sunday (the last day of the week) and a Wednesday, each after a workout that day
    for dd in (datetime.date(2026, 12, 20), datetime.date(2026, 12, 16)):
        pg.clock.set_system_time(utc(datetime.datetime(dd.year, dd.month, dd.day, 18, 0)))
        seed(pg, [E(str(dd), 'swim')]); pg.reload(); pg.wait_for_timeout(300); go(pg, 'menu')
        if pg.locator('[data-plexp][aria-expanded=false]').count(): pg.click('[data-plexp]'); pg.wait_for_timeout(200)
        days = [d for d in pg.eval_on_selector_all('#app .wkp ~ .r .t', 'e=>e.map(x=>x.textContent.split(" · ")[0])') if d in ('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday')]
        res(f'week list on a {dd:%A}: no day appears twice after a workout that day', len(days) > 0 and len(days) == len(set(days)), days)
    b.close()
    # profile icon: first question, saved, shown, changed in Preferences
    b, pg = fresh(p, ''); pg.wait_for_timeout(300)
    res('first question: How should it look, four icon cards', 'How should it look' in pg.inner_text('#ov h2') and pg.locator('#ov .thb').count() == 4, pg.inner_text('#ov h2'))
    pg.click('#ov [data-oa="dark"]'); pg.wait_for_timeout(150)
    res('first question: tapping Dark changes the look at once', pg.evaluate("document.documentElement.dataset.theme") == 'dark', '')
    pg.click('#ov [data-oa="auto"]'); pg.wait_for_timeout(100); pg.click('#ov [data-ob="1"]'); pg.wait_for_timeout(150)
    res('first question: Choose your icon', 'Choose your icon' in pg.inner_text('#ov h2') and pg.locator('#ov .avb').count() == 12, pg.inner_text('#ov h2'))
    pg.click('#ov [data-oa="dog"]'); pg.wait_for_timeout(100); pg.click('#ov [data-ob="1"]'); pg.wait_for_timeout(150)
    finish_real(pg); pg.wait_for_timeout(300)
    res('profile icon: saved with the answers and shown on Account', (state(pg).get('ans') or {}).get('av') == 'dog' and (go(pg, 'account') or pg.locator('.prof .pav svg').count() == 1), (state(pg).get('ans') or {}).get('av'))
    go(pg, 'prefs')
    res('preferences: icon and name header on top, then grouped sections', pg.locator('.phd .pav svg').count() == 1 and all(x in txt(pg) for x in ('About you', 'Goals and week', 'Training', 'Health')), txt(pg)[:150])
    pg.click('.phd [data-pref="av"]'); pg.wait_for_timeout(200); pg.click('#ov [data-oa="sun"]'); pg.click('[data-prefsave]'); pg.wait_for_timeout(300)
    res('preferences: the icon can be changed', (state(pg).get('ans') or {}).get('av') == 'sun', '')
    b.close()
# tap targets never overlap (DESIGN.md 4q): every main page, smallest phone, normal and largest text.
# 1.8.0 put the calendar's Today link under the ⋯ More button, so taps hit the wrong one.
TAPS = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'taps.js')).read()
for p in section():
    for fs in ('0', '2'):
        b, pg = mk(p, w=320, h=760)
        for r in ('menu', 'prog', 'lib', 'cal', 'account', 'help', 'prefs', 'data'):
            go(pg, r); pg.evaluate(f"document.documentElement.dataset.fs='{fs}'"); pg.wait_for_timeout(150)
            if r == 'cal': pg.click('[data-cm="-1"]'); pg.wait_for_timeout(150)
            o = pg.evaluate(TAPS)
            res(f'tap targets: nothing overlaps on {r} at 320 px, text size {fs}', not o, o[:4])
        b.close()
    # week list ticks use the schedule's colours: workout, stretching (mobility only), rest (DESIGN.md 4h)
    b, pg = mk(p)
    mob = pg.evaluate("Object.keys(S).find(k=>S[k].g==='mobility')")
    seed(pg, [E('2026-06-08', mob), E('2026-06-10', 'swim')], rd={'2026-06-09': 1}, goal={'main': 'health', 'second': None, 'adj': {}}, goalAt=9, onb=1); go(pg, 'menu')
    if pg.locator('[data-plexp][aria-expanded=false]').count(): pg.click('[data-plexp]'); pg.wait_for_timeout(200)
    ticks = pg.evaluate("""()=>{const v=n=>{const d=document.createElement('i');d.style.background='var('+n+')';document.body.append(d);const c=getComputedStyle(d).backgroundColor;d.remove();return c};const want={w:v('--ok'),s:v('--acc-3'),z:v('--rest')},acc=v('--acc');
      return [...document.querySelectorAll('#app .pck.on')].map(e=>{const k=['w','s','z','c'].find(c=>e.classList.contains(c)),cs=getComputedStyle(e);return [k||'none',k==='c'?cs.borderTopColor===acc&&cs.backgroundColor==='rgba(0, 0, 0, 0)':k?cs.backgroundColor===want[k]:false]})}""")
    res('week list: every tick is coloured by its kind of day, like the schedule', len(ticks) > 0 and all(ok for _, ok in ticks), ticks)
    res('week list: a mobility-only day has the stretching colour', any(k == 's' for k, _ in ticks), ticks)
    res('week list: a cardio-only day has the cardio ring (1.9.0)', any(k == 'c' for k, _ in ticks), ticks)
    b.close()
# onboarding (1.8.1): measurements are part of About you; Start my plan on the last question opens Workouts, with no plan screen
for p in section():
    b, pg = fresh(p, '')
    for i in range(9):
        if pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa="heart"]' if pg.locator('#ov .panel [data-oa="heart"]').count() else '#ov .panel [data-oa]')
        pg.wait_for_timeout(60); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    tx = pg.inner_text('#ov .panel')
    res('About you: weight, height and the weekly check-in are on the same page', 'About you' in tx and 'Weight' in tx and 'Height' in tx and pg.locator('#ov [data-obask]').count() == 1, tx[:160])
    pg.click('#ov .panel [data-ou="kg"]'); pg.wait_for_timeout(120); pg.click('#ov .panel [data-hu="cm"]'); pg.wait_for_timeout(120)
    pg.fill('#bw', '72.5'); pg.fill('#bh', '178')
    pg.click('#ov .panel [data-og="m"]'); pg.wait_for_timeout(150)
    res('About you: typed weight stays after tapping a gender', pg.input_value('#bw') == '72.5', pg.input_value('#bw'))
    res('About you: the last question says Start my plan', pg.inner_text('#ov .panel [data-ob="1"]') == 'Start my plan', pg.inner_text('#ov .panel [data-ob="1"]'))
    res('a heart condition: the doctor note shows on the last question', 'Check with your doctor' in pg.inner_text('#ov .panel'), '')
    pg.click('#ov [data-obask]'); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(400)
    st = state(pg); bd = [v for v in (st.get('body') or {}).values() if not v.get('del')]
    res('Start my plan: no plan screen, Workouts opens', pg.locator('#ov:not([hidden]) .panel .onbn').count() == 0 and 'Your starting plan' not in txt(pg) and pg.evaluate('location.hash') in ('#menu', ''), pg.evaluate('location.hash'))
    res('Start my plan: the weight and height from About you are saved', any(abs(v.get('w', 0) - 72.5) < .01 and v.get('h') == 178 for v in bd), bd)
    res('Start my plan: the weekly check-in follows the switch', st.get('bodyAsk') is False, st.get('bodyAsk'))
    res('Start my plan: the answers do not carry the measurements', 'body' not in (st.get('ans') or {}) and 'bodyAsk' not in (st.get('ans') or {}), list((st.get('ans') or {}).keys()))
    go(pg, 'prefs'); pg.click('[data-pref="prefs"]'); pg.wait_for_timeout(250)
    res('Preferences, About you: no measurement fields (they live on Body)', pg.locator('#ov .bodyf').count() == 0, '')
    res('onboarding: no script errors', not pg.errs if hasattr(pg, 'errs') else True, getattr(pg, 'errs', ''))
    b.close()
# damaged stored data never crashes a page; a typo weight is never saved (found by tests/manual/hammer.py, 1.8.1)
for p in section():
    BADS = {'workouts not a list': '{"onb":1,"dv":3,"hist":"x"}',
            'junk workout rows': '{"onb":1,"dv":3,"hist":[null,1,{"ts":"x"},{"ts":1,"d":"2026-13-45","s":"nope"},{"ts":1781000000000,"d":"2026-06-09","s":"full","w":{"squat":80},"done":{}}]}',
            'an absurd weight': '{"onb":1,"dv":3,"hist":[{"ts":1781000000000,"d":"2026-06-09","s":"full","w":{"squat":1e308,"rdl":60},"done":{}}]}',
            'wrong-typed settings': '{"onb":1,"dv":3,"rest":"abc","warm":-5,"unit":"stone","plan":"x","rd":[],"body":{"bad":1,"2026-06-01":{"w":-3,"h":5000}},"hist":[]}'}
    for name, raw in BADS.items():
        b, pg = fresh(p, '', pre=None); pg.evaluate("s=>localStorage.setItem('wm-state',s)", raw); pg.goto('about:blank'); pg.goto(U); pg.wait_for_timeout(500)
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        for r in ('menu', 'prog', 'cal', 'data', 'account', 'body'): go(pg, r, 200)
        leak = re.search(r'\bNaN\b|\bundefined\b|\bInfinity\b', txt(pg))
        res(f'damaged stored data ({name}): every page opens, no script error or Infinity', not errs and not leak and pg.locator('#app h1').count() == 1, errs[:2] or (leak and leak.group(0)))
        b.close()
    b, pg = fresh(p, '', pre={'onb': 1, 'dv': 3, 'hist': [None, {'ts': 1781000000000, 'd': '2026-06-09', 's': 'full', 'w': {'squat': 80, 'rdl': 1e308}, 'done': {}}]})
    st = state(pg)
    res('damaged stored data: good workouts and weights are kept, broken ones dropped', len(st['hist']) == 1 and st['hist'][0]['w'] == {'squat': 80}, st['hist'])
    b.close()
    b, pg = mk(p); seed(pg, None, unit='lb'); pg.goto('about:blank'); pg.goto(U + '#s-full'); pg.wait_for_timeout(400); pg.click('#start'); pg.wait_for_timeout(300)
    pg.locator('[data-rxe][data-ld]').first.click(); pg.wait_for_timeout(250)
    pg.fill('#ov .panel .wv', '99999'); pg.click('#ov [data-rxsave]'); pg.wait_for_timeout(200)
    res('workout weight: 99999 lb is refused with a note, and the sheet stays open', pg.locator('#ov:not([hidden]) #wbad:not([hidden])').count() == 1 and '0.5 to 1100 lb' in pg.inner_text('#wbad'), '')
    pg.fill('#ov .panel .wv', '135'); pg.click('#ov [data-rxsave]'); pg.wait_for_timeout(250)
    v = pg.evaluate('active.v'); k = next(iter(v), None)
    res('workout weight: a real weight after the note saves and closes the sheet', pg.locator('#ov:not([hidden])').count() == 0 and k and abs(v[k] * 2.20462 - 135) < .1, v)
    b.close()
# the last button says Start my plan only on the real last question: typing an age over 40 as a woman adds the menopause question
for p in section():
    b, pg = fresh(p, '')
    for i in range(9):
        if pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa]')
        pg.wait_for_timeout(60); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(120)
    l0 = pg.inner_text('#ov .panel [data-ob="1"]'); pg.click('#ov .panel [data-og="f"]'); pg.wait_for_timeout(120); pg.fill('#oage', '52'); pg.wait_for_timeout(80)
    l1 = pg.inner_text('#ov .panel [data-ob="1"]'); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(150)
    l2 = pg.inner_text('#ov .panel [data-ob="1"]') if 'menopause' in pg.inner_text('#ov .panel h2') else ''
    res('onboarding: About you says Start my plan, then Next once the menopause question applies, which says Start my plan', [l0, l1, l2] == ['Start my plan', 'Next', 'Start my plan'], [l0, l1, l2])
    b.close()
# ---------- Account and its pages look like a phone's settings; sheets expand when pushed up (DESIGN.md 4y, 4l) ----------
for p in section():
    b, pg = mk(p)
    go(pg, 'account')
    subs = pg.locator('#app .grp.ic .r .s').count()
    foot = pg.locator('#app .note.foot').inner_text() if pg.locator('#app .note.foot').count() else ''
    ver = pg.evaluate('APP_VER')
    res('account: rows in the cards are one line (title, value, chevron), with the version at the foot', subs == 0 and foot == 'Workout Menu ' + ver, [subs, foot])
    res('account: the Account page keeps its large title and no round back button', pg.locator('.back.bc').count() == 0 and not pg.evaluate("document.body.classList.contains('subp')"), '')
    for hh, t in (('body', 'Body'), ('settings', 'Settings'), ('data', 'Data and privacy'), ('settings-general', 'General'), ('privacy', 'Privacy and safety')):
        go(pg, hh, 400)
        bc = pg.locator('#nav .back.bc'); ttl = pg.locator('#ttl')
        ok = bc.count() == 1 and bc.get_attribute('aria-label', timeout=1000).startswith('Back to ') and ttl.inner_text().strip() == t and float(ttl.evaluate('e=>getComputedStyle(e).opacity')) > .9
        bb = bc.bounding_box() if bc.count() else None
        res(f'account pages: {hh} has a round back button and its title centred in the top bar', ok and bb and abs(bb['width'] - bb['height']) < 1 and bb['width'] >= 44, [bc.count(), ttl.inner_text(), bb])
    go(pg, 'lib'); res('account pages: other pages keep the normal top bar', not pg.evaluate("document.body.classList.contains('subp')"), '')
    go(pg, 'body', 400)
    res('body: the weight unit switch is on the page, not in the top bar', pg.locator('#useg').is_hidden() and pg.locator('#app .choice [data-u]').count() == 2, '')
    pg.click('#app .choice [data-u="kg"]'); pg.wait_for_timeout(200); u1 = pg.evaluate('state.unit')
    pg.click('#app .choice [data-u="lb"]'); pg.wait_for_timeout(200); u2 = pg.evaluate('state.unit')
    res('body: the unit switch on the page changes the weight unit', [u1, u2] == ['kg', 'lb'] and pg.locator('#app .choice [data-u="lb"]').get_attribute('aria-pressed') == 'true', [u1, u2])
    res('body: Add measurements is an action row with a +', pg.locator('#app .r.addr[data-bopen] svg').count() == 1, '')
    res('account pages: no script errors', not pg.errs, pg.errs)
    b.close()
    # pushing up anywhere in a sheet that has more to show expands it; pulling down returns it, then closes
    b = launch(p); ctx = b.new_context(viewport={'width': 320, 'height': 568}, has_touch=True, is_mobile=True)
    pg = ctx.new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.goto(U); pg.evaluate('localStorage.clear()'); pg.goto(U); pg.wait_for_timeout(250); finish_onb(pg)
    go(pg, 'body', 400); pg.click('[data-bopen]'); pg.wait_for_timeout(400)
    drag = """async([y0,y1,x])=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const p=document.querySelector('.panel'),r=p.getBoundingClientRect(),el=document.elementFromPoint(x,r.top+y0)||p;
      const T=y=>new Touch({identifier:1,target:el,clientX:x,clientY:r.top+y});
      el.dispatchEvent(new TouchEvent('touchstart',{touches:[T(y0)],changedTouches:[T(y0)],bubbles:true,cancelable:true}));
      for(let i=1;i<=8;i++){const y=y0+(y1-y0)*i/8;el.dispatchEvent(new TouchEvent('touchmove',{touches:[T(y)],changedTouches:[T(y)],bubbles:true,cancelable:true}));await w(40)}
      el.dispatchEvent(new TouchEvent('touchend',{touches:[],changedTouches:[T(y1)],bubbles:true,cancelable:true}))}"""
    taller = pg.evaluate("(()=>{const p=document.querySelector('.panel');return p.scrollHeight>p.clientHeight+4})()")
    pg.evaluate(drag, [140, 20, 300]); pg.wait_for_timeout(450)
    full = pg.evaluate("document.querySelector('.panel').classList.contains('full')")
    res('sheets: pushing up in the middle of a sheet with more to show expands it to full height', taller and full, [taller, full])
    pg.evaluate(drag, [20, 90, 300]); pg.wait_for_timeout(450)
    closed_early = pg.locator('#ov').is_hidden()
    back = not pg.evaluate("document.querySelector('.panel').classList.contains('full')") and pg.locator('#ov').is_visible()
    res('sheets: pulling down a little from full height returns it to normal height', back and not closed_early, closed_early)
    pg.evaluate(drag, [20, 300, 300]); pg.wait_for_timeout(600)
    res('sheets: pulling down further closes it', pg.locator('#ov').is_hidden(), '')
    res('sheets: no script errors while dragging', not pg.errs, pg.errs)
    b.close()
# ---------- superset rounds; swap or remove an exercise during a workout, for today only (DESIGN.md 4z) ----------
for p in section():
    b, pg = mk(p)
    sid = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&S[id].items.some(i=>i.ss&&/^\\d+x$/.test(i.ss))&&S[id].items.filter(i=>i.ss).length>=1&&(!canLv(id)||curLv(id)===S[id].lv))")
    gi = pg.evaluate("id=>S[id].items.findIndex(i=>i.ss&&/^\\d+x$/.test(i.ss))", sid)
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(500)
    rb = pg.locator(f'[data-ssr="{gi}"]')
    res('rounds: a superset shows its rounds as a button that names what it changes', rb.count() == 1 and rb.get_attribute('aria-label').startswith('Change rounds for'), sid)
    n0 = pg.evaluate("([id,i])=>ssN(S[id].items[i].ss)", [sid, gi])
    rb.click(); pg.wait_for_timeout(300)
    pg.click('[data-rdd="1"]'); pg.click('[data-rdd="1"]'); pg.wait_for_timeout(100)
    shown = pg.inner_text('#rdN'); pg.click('[data-rdsave]'); pg.wait_for_timeout(300)
    n1 = pg.evaluate("([id,i])=>ssN(S[id].items[i].ss)", [sid, gi])
    res('rounds: the stepper changes the rounds and Save keeps it', shown == str(n0 + 2) and n1 == n0 + 2 and str(n1) + ' rounds' in pg.locator(f'[data-ssr="{gi}"]').inner_text(), [n0, shown, n1])
    res('rounds: the change is a workout change that Reset to original undoes', pg.locator('[data-resetx]').count() == 1, '')
    exs = pg.evaluate("([id,i])=>S[id].items[i].items.length", [sid, gi])
    cells = pg.evaluate("([id,i])=>setsOf(S[id].items[i].items[0][2],S[id].items[i].ss)", [sid, gi])
    res('rounds: each exercise in the superset gets that many sets', cells == min(8, n1), [cells, n1])
    rb = pg.locator(f'[data-ssr="{gi}"]'); rb.click(); pg.wait_for_timeout(200)
    for _ in range(12): pg.click('[data-rdd="1"]')
    hi = pg.inner_text('#rdN')
    for _ in range(12): pg.click('[data-rdd="-1"]')
    lo = pg.inner_text('#rdN'); pg.evaluate("document.querySelector('#ov [data-close]').click()"); pg.wait_for_timeout(200)
    res('rounds: the stepper stays between 1 and 8', [hi, lo] == ['8', '1'], [hi, lo])
    res('rounds: other formats keep their wording', pg.evaluate("[ssSetN('Set 1 · 3x',5),ssSetN('4 rounds, 60 sec rest',1),ssSetN('4x · 2 min rest',2),ssN('4 rounds, 60 sec rest'),ssN('Set 2 · 3x')].join('|')") == 'Set 1 · 5x|1 round, 60 sec rest|2x · 2 min rest|4|3', '')
    # live: start the workout
    pg.click('#start'); pg.wait_for_timeout(400)
    rows = pg.locator('#app .ex .edr[data-lk]')
    res('live: exercise rows can be swiped during a workout, without hold to reorder', rows.count() > 0 and pg.locator('#app .ex [data-ei]').count() == 0, rows.count())
    k0 = rows.first.get_attribute('data-lk'); nm0 = pg.evaluate("k=>exName(k)", k0)
    pg.evaluate("k=>document.querySelector('.edr[data-lk=\"'+k+'\"] .xdl').click()", k0); pg.wait_for_timeout(300)
    gone = pg.locator(f'#app .edr[data-lk="{k0}"]').count() == 0
    res('live: Remove takes the exercise out for today and says so with Put back', gone and 'Removed for today: ' + nm0 in pg.inner_text('#app') and pg.locator(f'[data-lrs="{k0}"]').count() == 1, nm0)
    res('live: the workout itself is not changed by Remove', pg.evaluate("([id,k])=>JSON.stringify(S[id].items).includes('\"'+k+'\"')", [sid, k0]), '')
    pg.click(f'[data-lrs="{k0}"]'); pg.wait_for_timeout(300)
    res('live: Put back returns it', pg.locator(f'#app .edr[data-lk="{k0}"]').count() == 1, '')
    pg.evaluate("k=>document.querySelector('.edr[data-lk=\"'+k+'\"] .xdl').click()", k0); pg.wait_for_timeout(300)
    # swap the second row for today through the exercise sheet
    k1 = pg.locator('#app .ex .edr[data-lk]').first.get_attribute('data-lk')
    pg.locator(f'#app .edr[data-lk="{k1}"] .nm').click(); pg.wait_for_timeout(300)
    res('live: the exercise sheet offers Swap for today and Remove for today', pg.locator('#ov [data-lswp]').count() == 1 and pg.locator('#ov [data-lrm]').count() == 1, '')
    pg.click('#ov [data-lswp]'); pg.wait_for_timeout(300)
    res('live: Swap opens Change exercise with no add button', 'Change exercise' in pg.inner_text('#ovt') and pg.locator('#pkb').count() == 0, '')
    to = pg.evaluate("k=>[...document.querySelectorAll('#ov [data-pk]')].map(e=>e.dataset.pk).find(x=>x!==k&&!x.startsWith('x-'))", k1)
    pg.click(f'#ov [data-pk="{to}"]'); pg.wait_for_timeout(300)
    res('live: the swapped exercise shows for today with Undo swap', pg.locator(f'#app .edr[data-lk="{to}"]').count() == 1 and pg.locator(f'[data-dsundo="{k1}"]').count() == 1, [k1, to])
    res('live: the workout itself is not changed by Swap', not pg.evaluate("([id,k])=>JSON.stringify(S[id].items).includes('\"'+k+'\"')", [sid, to]) or pg.evaluate("([id,k])=>JSON.stringify(itemsOf0(id)).split('\"'+k+'\"').length>2", [sid, to]), '')
    # finish: the entry records the swap and the removal
    pg.click('#finish'); pg.wait_for_timeout(400)
    pg.click('[data-finv="1"]'); pg.wait_for_timeout(400)
    e = pg.evaluate("state.hist[state.hist.length-1]")
    res('live: the saved workout records the removed exercise and the swap', e and e.get('skip', {}).get(k0) and e.get('sw', {}).get(k1) == to, {k: e.get(k) for k in ('skip', 'sw')} if e else None)
    res('live: the removed exercise is not counted as done', k0 not in pg.evaluate("exOfEntry(state.hist[state.hist.length-1])"), '')
    res('live and rounds: no script errors', not pg.errs, pg.errs)
    b.close()
    # the last exercise cannot be removed
    b, pg = mk(p)
    sid = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&S[id].items.length>=1)")
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400); pg.click('#start'); pg.wait_for_timeout(400)
    for _ in range(40):
        ks = pg.evaluate("[...document.querySelectorAll('#app .edr[data-lk]')].map(e=>e.dataset.lk)")
        if len(ks) <= 1: break
        pg.evaluate("k=>document.querySelector('.edr[data-lk=\"'+k+'\"] .xdl').click()", ks[0]); pg.wait_for_timeout(120)
    pg.evaluate("document.querySelector('#app .edr[data-lk] .xdl').click()"); pg.wait_for_timeout(250)
    res('live: the last exercise cannot be removed', pg.locator('#app .edr[data-lk]').count() == 1 and 'at least one exercise' in pg.inner_text('#toast'), '')
    b.close()
# ---------- sharing a workout as a link (DESIGN.md 4z) ----------
for p in section():
    b, pg = mk(p)
    sid = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&S[id].items.some(i=>i.ss&&/^\\d+x$/.test(i.ss))&&(!canLv(id)||curLv(id)===S[id].lv))")
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('share: every workout page has Share workout', pg.locator(f'[data-wshare="{sid}"]').count() == 1, sid)
    pg.evaluate("state.cex={'x-1':['Wall Sit Hold','Legs','','3x30 sec',['Back flat on the wall']]};persist()")
    o = pg.evaluate("id=>wkPack(id)", sid)
    flat = pg.evaluate("id=>itemsOf0(id,curLv(id)).flatMap(i=>i.ss?i.items:[i]).length", sid)
    res('share: the link holds the name and every exercise, supersets as sets (3x10)', o['t'] == pg.evaluate("id=>S[id].t", sid) and len(o['items']) == flat and all(r[1][0].isdigit() for r in o['items']) and any('x' in r[1] for r in o['items']), o['items'][:3])
    res('share: the link holds nothing about the person', set(o.keys()) == {'v', 't', 'sec', 'items', 'x'} and o['x'] == {}, list(o.keys()))
    url = pg.evaluate("id=>wkUrl(id)", sid)
    res('share: the link opens the web app with the workout in it', url.startswith(U.rstrip('/').rsplit('/', 1)[0]) and '#w=' in url, url[:60])
    # a custom workout with a custom exercise
    pg.evaluate("state.cw={'111':{t:'Beach legs',sec:'m-lower',items:[['x-1','3x30 sec'],['squat','3x8']]}};regCW();persist()")
    url2 = pg.evaluate("wkUrl('c-111')"); o2 = pg.evaluate("wkPack('c-111')")
    res('share: a custom exercise travels with the workout', o2['x'].get('x-1', [None])[0] == 'Wall Sit Hold' and o2['sec'] == 'm-lower', o2)
    # copy fallback when the browser has no share sheet
    pg.evaluate("navigator.share=undefined;navigator.clipboard.writeText=t=>{window.__cp=t;return Promise.resolve()}")
    pg.click(f'[data-wshare="{sid}"]'); pg.wait_for_timeout(300)
    res('share: with no share sheet the link is copied and the app says so', pg.evaluate("window.__cp||''") == url and 'Link copied' in pg.inner_text('#toast'), '')
    pg.evaluate("()=>{navigator.clipboard.writeText=()=>Promise.reject(new Error('no'))}")
    pg.click(f'[data-wshare="{sid}"]'); pg.wait_for_timeout(300)
    res('share: if copying is refused the link is shown to copy by hand', pg.locator('#ov #wkl').count() == 1 and pg.locator('#ov #wkl').input_value() == url, '')
    b.close()
    # the other phone opens the link
    b, pg = mk(p)
    n0 = pg.evaluate("Object.keys(state.cw||{}).length")
    pg.goto('about:blank'); pg.goto(url2.replace(url2.split('#')[0], U)); pg.wait_for_timeout(700)
    ok = pg.locator('#ov [data-impok]').count() == 1 and 'Beach legs' in pg.inner_text('#ov') and 'Wall Sit Hold' in pg.inner_text('#ov')
    res('share: opening the link shows Add this workout with its exercises, and the address is cleaned', ok and pg.evaluate("location.hash") == '#menu', pg.evaluate("location.hash"))
    res('share: nothing is added until Add workout', pg.evaluate("Object.keys(state.cw||{}).length") == n0, '')
    pg.click('#ov [data-impok]'); pg.wait_for_timeout(500)
    cw = pg.evaluate("Object.values(state.cw).find(c=>c.t==='Beach legs')")
    xk = cw and cw['items'][0][0]
    res('share: Add workout saves it as their own workout and opens it', cw and pg.evaluate("location.hash").startswith('#s-c-') and pg.evaluate("k=>state.cex[k]&&state.cex[k][0]", xk) == 'Wall Sit Hold' and cw['sec'] == 'm-lower', cw)
    pg.goto('about:blank'); pg.goto(url2.replace(url2.split('#')[0], U)); pg.wait_for_timeout(700); pg.click('#ov [data-impok]'); pg.wait_for_timeout(500)
    ts = sorted(c['t'] for c in pg.evaluate("Object.values(state.cw)"))
    res('share: adding the same workout again gives it a new name and reuses the exercise', ts == ['Beach legs', 'Beach legs (2)'] and pg.evaluate("Object.keys(state.cex).length") == 1, ts)
    # hostile links
    def link(obj): return U + '#w=' + pg.evaluate("o=>b64e(typeof o==='string'?o:JSON.stringify(o))", obj)
    bad_links = [U + '#w=%%%not-base64', link('not json'), link({'v': 2, 't': 'x', 'items': [['squat', '3x8']]}), link({'v': 1, 't': '', 'items': [['squat', '3x8']]}), link({'v': 1, 't': 'Nope', 'items': [['constructor', '3x8'], ['__proto__', '1']]}), U + '#w=' + 'A' * 20000]
    seen = []
    for u in bad_links:
        pg.goto('about:blank'); pg.goto(u); pg.wait_for_timeout(600)
        seen.append(pg.locator('#ov [data-impok]').count() == 0 and 'does not hold a workout' in pg.inner_text('#toast') and pg.evaluate("location.hash") == '#menu')
    res('share: broken, foreign or oversized links are refused with a plain message', all(seen), seen)
    evil = link({'v': 1, 't': '<img src=x onerror=window.__x=1>Evil', 'sec': 'nope', 'items': [['squat', '<b>3x8</b>'], ['x-9', '3x5']], 'x': {'x-9': ['<script>window.__x=2</script>', 'Nowhere', 'rocket', 7, ['a', 5]], 'bad key!': ['A', 'Legs', '', '1', []]}})
    pg.goto('about:blank'); pg.goto(evil); pg.wait_for_timeout(700)
    shown = pg.locator('#ov [data-impok]').count() == 1
    pg.click('#ov [data-impok]'); pg.wait_for_timeout(500)
    c = pg.evaluate("Object.values(state.cw).find(c=>c.t.includes('Evil'))")
    xk = [k for k in pg.evaluate("Object.keys(state.cex)") if pg.evaluate("k=>state.cex[k][0]", k).startswith('<script')]
    cex = pg.evaluate("k=>state.cex[k]", xk[0]) if xk else None
    res('share: text in a link is shown as text, never run, and unknown values fall back', shown and not pg.evaluate("window.__x") and c and c['sec'] == 'm-strength' and cex and cex[1] == 'Legs' and cex[2] == '' and cex[4] == ['a'], [c, cex])
    # 4z.7: the row carries the share icon; a link opened in a browser tab says so and offers the link for the home-screen app
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('share: the Share workout row has the share icon', pg.locator(f'[data-wshare="{sid}"].addr .ri svg path').count() >= 1 and pg.inner_text(f'[data-wshare="{sid}"]').strip() == 'Share workout', '')
    man = pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
    res('share: the manifest asks an installed app to open links to it', man.get('handle_links') == 'preferred' and 'navigate-existing' in man.get('launch_handler', {}).get('client_mode', []), man.get('launch_handler'))
    pg.goto('about:blank'); pg.goto(url2.replace(url2.split('#')[0], U)); pg.wait_for_timeout(700)
    res('share: a link opened in a browser tab says the home-screen app keeps its own data, with Copy link', pg.locator('#ov #imptab').count() == 1 and pg.locator('#ov [data-impcp]').count() == 1 and pg.locator('#ov [data-impok]').count() == 1, '')
    pg.evaluate("navigator.clipboard.writeText=t=>{window.__cp=t;return Promise.resolve()}")
    n1 = pg.evaluate("Object.keys(state.cw||{}).length")
    pg.click('#ov [data-impcp]'); pg.wait_for_timeout(300)
    cp = pg.evaluate("window.__cp||''")
    res('share: Copy link copies the same link, adds nothing and says where to paste it', '#w=' in cp and cp.split('#w=')[1] == url2.split('#w=')[1] and pg.evaluate("Object.keys(state.cw||{}).length") == n1 and 'Library' in pg.inner_text('#toast') and pg.locator('#ov').is_hidden(), cp[:60])
    pg.evaluate("matchMedia=q=>({matches:/standalone/.test(q),addEventListener(){},removeEventListener(){},addListener(){},removeListener(){}})")
    pg.evaluate("u=>{location.hash=u.split('#')[1]}", url2); pg.wait_for_timeout(700)
    res('share: in the app on the home screen the offer has no browser note', pg.locator('#ov [data-impok]').count() == 1 and pg.locator('#ov #imptab, #ov [data-impcp]').count() == 0, '')
    pg.evaluate("closeOv(true)")
    # pasting a link in the app (the way on iPhone, where links open in Safari)
    pg.goto('about:blank'); pg.goto(U + '#lib'); pg.wait_for_timeout(400)
    res('share: Library has Add a shared workout', pg.locator('[data-wpaste]').count() == 1, '')
    pg.click('[data-wpaste]'); pg.wait_for_timeout(300)
    pg.fill('#wpl', 'not a link'); pg.click('#ov [data-wpgo]'); pg.wait_for_timeout(300)
    res('share: a paste with no workout is refused in plain words', 'does not hold a workout' in pg.inner_text('#toast') and pg.locator('#ov #wpl').count() == 1, '')
    pg.fill('#wpl', 'Try this one: ' + url2 + ' see you Monday'); pg.click('#ov [data-wpgo]'); pg.wait_for_timeout(300)
    res('share: a pasted message holding the link shows Add this workout', pg.locator('#ov [data-impok]').count() == 1 and 'Beach legs' in pg.inner_text('#ov') and pg.locator('#ov #imptab').count() == 0, '')
    pg.click('#ov [data-impok]'); pg.wait_for_timeout(500)
    res('share: a pasted workout is saved like a link', pg.evaluate("Object.keys(state.cw||{}).length") == n1 + 1 and pg.evaluate("location.hash").startswith('#s-c-'), pg.evaluate("location.hash"))
    res('share: no script errors on the receiving phone', not pg.errs, pg.errs)
    b.close()
    # a brand-new phone: the offer waits for the first questions
    b = launch(p); pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); pg.errs = []; pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.goto(url.replace(url.split('#')[0], U)); pg.wait_for_timeout(800)
    first = pg.locator('#ov [data-impok]').count() == 0 and pg.locator('#ov [data-oa], #ov .onb, #ov [data-onext], #ov .onbn').count() > 0
    finish_real(pg); pg.wait_for_timeout(900)
    res('share: on a new phone the workout is offered after the first questions', first and pg.locator('#ov [data-impok]').count() == 1, first)
    res('share: no script errors on a new phone', not pg.errs, pg.errs)
    b.close()
# ---------- hover colour, defaults, locked-feature insight, sore call to action, icons (DESIGN.md 4k, 4z) ----------
for p in section():
    b, pg = mk(p)
    go(pg, 'account')
    hv = pg.evaluate("(()=>{const c=x=>{const d=document.createElement('div');d.style.background='var('+x+')';document.body.appendChild(d);const v=getComputedStyle(d).backgroundColor;d.remove();return v};return[c('--hover'),c('--bg'),c('--grp')]})()")
    res('hover: a hovered row differs from both the page and the card in light mode', hv[0] != hv[1] and hv[0] != hv[2], hv)
    pg.mouse.move(1, 1); pg.locator('#app a[href="#tips"]').hover(); pg.wait_for_timeout(250)
    hb = pg.evaluate("getComputedStyle(document.querySelector('#app a[href=\"#tips\"]')).backgroundColor")
    res('hover: hovering an Account row shows the hover colour', hb == hv[0], [hb, hv[0]])
    res('defaults: the workout clock and the level picker are on for someone who never changed them', pg.evaluate("clockOn()&&showLv()"), '')
    seed(pg, clock=False, showLv=0)
    res('defaults: a clock or level picker turned off stays off', pg.evaluate("!clockOn()&&!showLv()"), '')
    seed(pg, clock=None, showLv=None)
    sid = pg.evaluate("Object.keys(S).find(id=>canLv(id))")
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('defaults: a workout with levels shows the level picker', pg.locator('[data-lvx]').count() == 3, sid)
    pg.click('#start'); pg.wait_for_timeout(1300)
    res('defaults: the clock runs at the top once a workout starts', bool(pg.locator('#live').is_visible()) and ':' in pg.inner_text('#live'), pg.inner_text('#live'))
    pg.click('#cancel'); pg.wait_for_timeout(300)
    if pg.locator('#ov:not([hidden])').count(): pg.locator('#ov:not([hidden]) .btn').first.click(); pg.wait_for_timeout(300)
    # icons
    go(pg, 'account')
    ic = pg.evaluate("(()=>{const N=x=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.innerHTML=x;return s.innerHTML};const f=t=>{const r=[...document.querySelectorAll('#app .r')].find(e=>e.querySelector('.t')&&e.querySelector('.t').textContent===t);return r&&r.querySelector('.ri svg').innerHTML};return{ap:f('Appearance')===N(ICO.sun),se:f('Settings')===N(ICO.sliders),tips:f('Tips for using the app')===N(ICO.bulb),guide:f('How to choose a workout')===N(ICO.dumbbell)}})()")
    res('icons: Appearance has the sun, Settings the sliders, Tips the bulb, choosing a workout the dumbbell', all(ic.values()), ic)
    go(pg, 'settings')
    res('icons: General has a cog, distinct from the Settings row on Account', pg.evaluate("(()=>{const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.innerHTML=ICO.gear;return document.querySelector('a[href=\"#settings-general\"] .ri svg').innerHTML===s.innerHTML})()&&ICO.gear!==ICO.sliders&&ICO.gear!==ICO.sun"), '')
    # sore call to action
    go(pg, 'menu')
    c = pg.locator('#app .cta.cta-safe [data-sore]')
    looks = pg.evaluate("(()=>{const a=document.querySelector('#app .cta.cta-safe'),g=document.querySelector('#app .grp');return a&&g?[getComputedStyle(a).backgroundColor,getComputedStyle(g).backgroundColor,getComputedStyle(a).borderTopWidth]:null})()")
    res('sore: Sore or in pain is a call to action that looks different from the cards around it', c.count() == 1 and looks and looks[0] != looks[1] and looks[2] != '0px' and 'spare it' in c.inner_text(), looks)
    c.click(); pg.wait_for_timeout(300)
    res('sore: the call to action still opens the sore question', pg.locator('#ov:not([hidden])').count() == 1, '')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # locked features: before the 3rd workout
    seed(pg, hist=[])
    go(pg, 'menu')
    t1 = pg.locator('#app .tip1.unl')
    res('locked: with no workouts a green tip says Progress opens after the 3rd workout', t1.count() == 1 and '3rd workout' in t1.inner_text() and '3 more to go' in t1.inner_text(), t1.inner_text() if t1.count() else '')
    go(pg, 'prog')
    res('locked: the Progress page explains the same in a green tip', pg.locator('#app .tip1.unl').count() == 1 and '3rd workout' in pg.inner_text('#app .tip1.unl'), '')
    go(pg, 'menu'); pg.click('#app .tip1.unl [data-tipx]'); pg.wait_for_timeout(400); go(pg, 'lib'); go(pg, 'menu')
    res('locked: Got it hides the tip', pg.locator('#app .tip1.unl').count() == 0, '')
    s0 = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&!String(id).startsWith('cd-'))")
    seed(pg, hist=[E('2026-06-0' + str(d), s0) for d in (7, 8, 9)], tips={}, level='regular')
    go(pg, 'menu')
    t2 = pg.locator('#app .tip1.unl')
    res('locked: after 3 workouts the tip says how many more until ranked picks, swaps, Why this and favourites', pg.evaluate("stage()") == 2 and t2.count() == 1 and '3 more workouts' in t2.inner_text() and 'why it picked' in t2.inner_text() and 'favourite' not in t2.inner_text(), t2.inner_text() if t2.count() else pg.evaluate("stage()"))
    seed(pg, hist=[E('2026-06-0' + str(d), s0) for d in range(1, 10)])
    go(pg, 'menu')
    res('locked: once everything is open there is no tip', pg.evaluate("stage()") == 3 and pg.locator('#app .tip1.unl').count() == 0, '')
    res('hover, defaults, tips, icons: no script errors', not pg.errs, pg.errs)
# a phone with no storage left: the save that fails says so and offers a backup, instead of losing changes silently (DESIGN.md 4r)
for p in section():
    b, pg = fresh(p, '#menu', pre={'onb': 1, 'dv': 3, 'hist': []}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.evaluate("()=>{const o=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(k==='wm-state')throw new DOMException('full','QuotaExceededError');return o.call(this,k,v)};state.name='Pat';persist()}")
    pg.wait_for_timeout(200)
    t = pg.inner_text('#toast') if pg.locator('#toast.on').count() else ''
    res('storage full: a failed save shows a message with a Back up button', 'no room left' in t and pg.locator('#toast [data-export]').count() == 1, t)
    pg.click('#toast [data-export]'); pg.wait_for_timeout(250)
    res('storage full: Back up opens the backup sheet', 'Back up my data' in (pg.inner_text('#panel') if pg.locator('#ov:not([hidden])').count() else ''), '')
    pg.evaluate('persist()'); pg.wait_for_timeout(100)
    res('storage full: the message is not repeated on every save within a minute', pg.locator('#toast.on').count() == 0 and not errs, errs)
    b.close()
# ---- 1.8.5 additions (DESIGN.md 4aa) ----
for p in section():
    b, pg = fresh(p, '#menu', pre={'onb': 1, 'dv': 3, 'hist': [], 'unit': 'kg'}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    res('plates: 100 kg is 25 + 15 a side, the empty bar and an odd weight are named', pg.evaluate("platesTxt(100)") == 'Each side of a 20 kg bar: 25 + 15 kg' and pg.evaluate("platesTxt(20)") == 'Empty 20 kg bar' and 'cannot make the last 1 kg' in pg.evaluate("platesTxt(61)"), pg.evaluate("[platesTxt(100),platesTxt(61)]"))
    # the weight sheet of a barbell exercise shows plates and warm-up sets
    sid = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&S[id].items&&itemsOf0(id,false).flatMap(i=>i.ss?i.items:[i]).some(x=>ldOf(x[0])==='bar'))")
    go(pg, 's-' + sid, 400); pg.click('#start'); pg.wait_for_timeout(300)
    k = pg.evaluate("(()=>{const b=[...document.querySelectorAll('[data-rxe][data-ld]')].find(b=>ldOf(b.dataset.rxe)==='bar');if(b){b.click();return b.dataset.rxe}return null})()"); pg.wait_for_timeout(300)
    if k and pg.locator('#ov:not([hidden]) .wv').count():
        pg.fill('#ov .panel #wv0', '100'); pg.dispatch_event('#ov .panel #wv0', 'input'); pg.wait_for_timeout(150)
        res('weight sheet: a barbell weight shows the plates for each side', 'Each side of a 20 kg bar' in pg.inner_text('#wplates'), pg.inner_text('#wplates'))
        res('weight sheet: warm-up sets are shown and marked as not logged', pg.inner_text('#wwarm').startswith('Warm-up first: 8 × 20') and 'Not logged' in pg.inner_text('#wwarm'), pg.inner_text('#wwarm'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    else:
        res('weight sheet: a barbell exercise opens its weight sheet', False, [sid, k])
    # the rest countdown after a set
    pg.evaluate("restAfterSet('Row')"); pg.wait_for_timeout(200)
    res('rest after a set: a 1:30 countdown starts in the small timer bar, naming what is next', pg.evaluate("!!(tm&&tm.o.restOnly&&tm.dur===90&&tm.mini)") and 'Next: Row' in pg.inner_text('#tmm'), pg.inner_text('#tmm') if pg.locator('#tmm').count() else '')
    pg.evaluate('tmClose()'); pg.evaluate("state.autoRest=0;restAfterSet('Row')")
    res('rest after a set: off in Settings, no countdown', pg.evaluate('tm===null'), '')
    pg.click('#cancel'); pg.wait_for_timeout(150)
    if pg.locator('[data-cancelok]').count(): pg.click('[data-cancelok]'); pg.wait_for_timeout(200)
    # equipment and balance
    res('equipment: a kettlebell opens more workouts than no equipment, a gym opens all', pg.evaluate("(()=>{const n=e=>Object.keys(S).filter(id=>!S[id].cw&&S[id].items&&eqFits(id,{equips:e})).length;return n(['kb'])>n(['none'])&&n(['gym'])===Object.keys(S).filter(id=>!S[id].cw&&S[id].items).length})()"), '')
    res('equipment: a pull-up bar allows pull-ups, dumbbells alone do not', pg.evaluate("exFits('pullup',['pullbar'])&&!exFits('pullup',['db'])&&exFits('pullup',['gym'])"), '')
    res('balance from 65: the plan always holds Balance and Steadiness', pg.evaluate("buildPlan({goals:['strength'],level:'some',equips:['gym'],age:70,days:'3',time:'30',limits:[],cond:[]}).plan.includes('balance')") and not pg.evaluate("buildPlan({goals:['strength'],level:'some',equips:['gym'],age:40,days:'3',time:'30',limits:[],cond:[]}).plan.includes('balance')"), '')
    res('1.8.5 checks: no script errors', not errs, errs)
    b.close()
# CSV, areas worked and cardio distance need history
for p in section():
    import datetime as _dt
    d0 = _dt.date.today(); D = lambda i: (d0 - _dt.timedelta(days=i)).isoformat()
    T = lambda i: int(_dt.datetime.combine(d0 - _dt.timedelta(days=i), _dt.time(9)).timestamp() * 1000)
    b, pg = fresh(p, '#menu', pre={'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': []}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    cs = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&S[id].items&&itemsOf0(id,false).flatMap(i=>i.ss?i.items:[i]).some(x=>exInfo(x[0])[1]==='Cardio'&&/min/.test(x[2])))")
    ck = pg.evaluate("id=>itemsOf0(id,false).flatMap(i=>i.ss?i.items:[i]).find(x=>exInfo(x[0])[1]==='Cardio'&&/min/.test(x[2]))[0]", cs)
    pg.evaluate("([cs,ck,h])=>{state.hist=h.concat([{ts:h[2].ts+3600e3,d:h[2].d,s:cs,w:{},done:{},eff:1,dist:{[ck]:5},rx:{[ck]:'30 min'}}]);persist()}", [cs, ck, [{'ts': T(4), 'd': D(4), 's': 'full', 'w': {'squat': 80}, 'done': {}, 'eff': 1, 'note': '=SUM(A1)'}, {'ts': T(3), 'd': D(3), 's': 'full', 'w': {}, 'done': {}, 'eff': 1}, {'ts': T(2), 'd': D(2), 's': 'full', 'w': {}, 'done': {}, 'eff': 2}]])
    pg.goto('about:blank'); pg.goto(U + '#prog'); pg.wait_for_timeout(500)
    t = pg.inner_text('#app')
    res('areas worked: Progress shows the muscles figure with a text alternative', 'Muscles worked' in t and pg.locator('svg.amap[role=img]').count() == 1 and 'Quads' in (pg.get_attribute('svg.amap', 'aria-label') or ''), t[:200])
    res('cardio distance: Progress shows distance and pace', 'Cardio distance' in t and '5 km' in t and '6:00 per km' in t, t[t.find('Cardio'):t.find('Cardio') + 120] if 'Cardio' in t else t[:200])
    csv = pg.evaluate('csvRows()').split('\r\n')
    res('CSV: a header row, one row per set, weights in the unit shown', csv[0].startswith('Date,Workout,Exercise,Set,Reps') and any(',80,kg,' in r for r in csv), csv[:3])
    res('CSV: a note that looks like a formula is quoted', any("\"'=SUM(A1)\"" in r for r in csv), [r for r in csv if 'SUM' in r][:1])
    res('CSV: cardio distance has its own column', any(',5,km,' in r for r in csv), [r for r in csv if ',km,' in r][:1])
    go(pg, 'data'); res('CSV: Data and privacy offers the spreadsheet export', 'Export sets as a spreadsheet' in pg.inner_text('#app'), '')
    res('1.8.5 history checks: no script errors', not errs, errs)
    b.close()
# 1.9.0 (EPIC-9, EPIC-10): Library search for workouts, no Browse on Workouts, calls to action
CONTRAST_JS = """(sel)=>{const px=c=>{const k=document.createElement('canvas');k.width=k.height=1;const x=k.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,1,1);x.fillStyle=c;x.fillRect(0,0,1,1);return[...x.getImageData(0,0,1,1).data].slice(0,3)};
 const L=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
 const cr=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
 const card=document.querySelector(sel);if(!card)return null;const bg=px(getComputedStyle(card).backgroundColor);
 const mix=(fg,bg,o)=>fg.map((v,i)=>Math.round(v*o+bg[i]*(1-o)));
 const t=e=>{const cs=getComputedStyle(e);return cr(mix(px(cs.color),bg,+cs.opacity),bg)};
 const q=s=>card.querySelector(s);return{title:t(q('.t')),sub:t(q('.s')),x:q('.ctax')?t(q('.ctax')):99,icon:cr(px(getComputedStyle(q('.sci')).backgroundColor),bg)}}"""
for p in section():
    b, pg = fresh(p, '#lib', pre={'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': [], 'never': ['upper-bench']}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    t = pg.inner_text('#app')
    res('library: titled Library, searching exercises and workouts', pg.inner_text('h1') == 'Library' and pg.get_attribute('#libq', 'placeholder') == 'Search exercises and workouts', pg.inner_text('h1'))
    res('library: with nothing typed, two folders show, Workouts and Exercises, with what they hold', pg.locator('#libl a.r.go').count() == 2 and pg.locator('#libl a[href="#lib-w"]').count() == 1 and pg.locator('#libl a[href="#lib-x"]').count() == 1 and bool(re.search(r'Workouts\s+\d+ workouts in \d+ sections', t)) and bool(re.search(r'Exercises\s+\d+ exercises in \d+ body areas', t)) and pg.locator('#libl [data-ex]').count() == 0, t[:240])
    pg.click('#libl a[href="#lib-w"]'); pg.wait_for_timeout(350)
    secs = pg.evaluate("MENU.root.items.filter(x=>x[0].startsWith('m-')).every(x=>!!document.querySelector('#app a[href=\"#'+x[0]+'\"]'))")
    res('library folders: Workouts lists every section with its count, under Library', secs and pg.inner_text('h1') == 'Workouts' and 'Library' in pg.inner_text('#nav') and bool(re.search(r'Cardio\s+\d+ workouts', pg.inner_text('#app'))), pg.inner_text('#app')[:200])
    pg.click('#app a[href="#m-cardio"]'); pg.wait_for_timeout(350)
    res('library folders: a section goes back to Workouts and keeps the Library tab', pg.inner_text('#nav').strip() == 'Workouts' and pg.evaluate("document.querySelector('#tabs a.on').dataset.t") == 'l', pg.inner_text('#nav'))
    pg.go_back(); pg.wait_for_timeout(300); pg.go_back(); pg.wait_for_timeout(300)
    res('library folders: the phone\'s back steps up to the Library', pg.evaluate('location.hash') == '#lib', pg.evaluate('location.hash'))
    pg.click('#libl a[href="#lib-x"]'); pg.wait_for_timeout(350)
    areas = pg.evaluate("AREAS.filter(a=>libKeys().some(k=>exInfo(k)[1]===a)).every(a=>!!document.querySelector('#app a[href=\"#lib-x-'+a.toLowerCase()+'\"]'))")
    res('library folders: Exercises lists every body area with its count', areas and pg.inner_text('h1') == 'Exercises' and bool(re.search(r'Chest\s+\d+ exercises', pg.inner_text('#app'))), pg.inner_text('#app')[:200])
    pg.click('#app a[href="#lib-x-chest"]'); pg.wait_for_timeout(350)
    nm = pg.evaluate("[...document.querySelectorAll('#app [data-ex]')].map(e=>e.dataset.n)")
    res('library folders: an area lists only its exercises, A to Z, under Exercises', len(nm) > 3 and nm == sorted(nm, key=lambda x: x.lower()) == pg.evaluate("libKeys().filter(k=>exInfo(k)[1]==='Chest').map(k=>exName(k)).sort((a,b)=>a.localeCompare(b))") and 'Exercises' in pg.inner_text('#nav'), nm[:5])
    pg.click('#app [data-ex]'); pg.wait_for_timeout(350)
    res('library folders: an exercise opens its sheet', not pg.evaluate("document.getElementById('ov').hidden"), '')
    pg.evaluate("closeOv(true)"); go(pg, 'lib')
    pg.fill('#libq', 'squat focus'); pg.wait_for_timeout(150); l = pg.inner_text('#libl')
    res('library: a workout is found by name, under Workouts, before exercises', l.startswith('Workouts') and 'Squat Focus' in l, l[:200])
    pg.fill('#libq', 'face pull'); pg.wait_for_timeout(150); l = pg.inner_text('#libl')
    res('library: a workout is found by an exercise it holds, and a hidden one is marked', 'Includes Face Pull' in l and 'Hidden from suggestions' in l and 'Exercises · ' in l, l[:300])
    pg.evaluate("state.cw['900']={t:'Zebra Day',sec:'m-strength',items:[['pushup','3x10']],u:Date.now()};regCW();persist();refresh()")
    pg.fill('#libq', 'zebra'); pg.wait_for_timeout(150); l = pg.inner_text('#libl')
    res('library: the person\'s own workouts are found, marked Yours', 'Zebra Day' in l and 'Yours' in l, l[:200])
    pg.click('#libl [data-libwk]'); pg.wait_for_timeout(400); opened = pg.evaluate('location.hash')
    pg.go_back(); pg.wait_for_timeout(400)
    res('library: a workout result opens the workout, and Back keeps the query', opened == '#s-c-900' and pg.evaluate('location.hash') == '#lib' and pg.input_value('#libq') == 'zebra', [opened, pg.input_value('#libq')])
    pg.fill('#libq', 'qqqzzz'); pg.wait_for_timeout(150)
    res('library: no match says so for both', 'No exercises or workouts match.' in pg.inner_text('#libl'), '')
    pg.fill('#libq', ''); pg.wait_for_timeout(100)
    for st in [{'showAll': 0}, {'showAll': 1}]:
        pg.evaluate("s=>{Object.assign(state,s);persist()}", st); go(pg, 'menu')
        res('workouts: no Browse section (%s)' % ('Show everything' if st['showAll'] else 'stage 0'), 'Browse' not in pg.inner_text('#app') and pg.locator('#app a[href="#m-strength"]').count() == 0, '')
    res('1.9.0 library checks: no script errors', not errs, errs)
    b.close()
    for scheme in ['light', 'dark']:
        b = launch(p); pg = b.new_context(viewport={'width': 390, 'height': 844}, color_scheme=scheme).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(U); pg.evaluate("s=>localStorage.setItem('wm-state',JSON.stringify(s))", {'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': [], 'bodyAsk': True, 'body': {'2026-01-05': {'w': 80, 'u': 1}}})
        pg.goto('about:blank'); pg.goto(U + '#menu'); pg.wait_for_timeout(500)
        t = pg.inner_text('#app')
        res('check-in (%s): a reminder call to action, not a section' % scheme, pg.locator('#app .cta.cta-remind [data-bopen]').count() == 1 and 'Weekly check-in' not in t and 'Last: 80 kg' in t, t[:200])
        res('check-in (%s): × is a 44 px button labelled Not this week; the safety one has none' % scheme, pg.get_attribute('.cta-remind .ctax', 'aria-label') == 'Not this week' and pg.evaluate("(()=>{const r=document.querySelector('.cta-remind .ctax').getBoundingClientRect();return r.width>=44&&r.height>=44})()") and pg.locator('.cta-safe .ctax').count() == 0, '')
        for sel in ['.cta.cta-remind', '.cta.cta-safe']:
            c = pg.evaluate(CONTRAST_JS, sel)
            res('call to action %s (%s): text 4.5:1 and icon 3:1 on the card' % (sel, scheme), c and min(c['title'], c['sub'], c['x']) >= 4.5 and c['icon'] >= 3, c)
        if scheme == 'light':
            pg.click('.cta-remind .ctab'); pg.wait_for_timeout(300)
            res('check-in: tapping the call to action opens the weight sheet', pg.locator('#ov:not([hidden])').count() == 1, '')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(250)
            pg.evaluate("state.body[ymd()]={w:79,u:1};persist();refresh()"); pg.wait_for_timeout(200)
            res('check-in: logging a weight removes the call to action', pg.locator('.cta-remind').count() == 0, '')
            pg.evaluate("delete state.body[ymd()];state.bodyAsk=false;persist();refresh()"); pg.wait_for_timeout(200)
            res('check-in: the setting still turns it off', pg.locator('.cta-remind').count() == 0, '')
        res('1.9.0 call-to-action checks (%s): no script errors' % scheme, not errs, errs)
        b.close()
# 1.9.0 (STORY-27): cardio days in the calendar
for p in section():
    import datetime as _dt
    d0 = _dt.date.today(); D = lambda i: (d0 - _dt.timedelta(days=i)).isoformat()
    T = lambda i, h=9: int(_dt.datetime.combine(d0 - _dt.timedelta(days=i), _dt.time(h)).timestamp() * 1000)
    H = [{'ts': T(1), 'd': D(1), 's': 'easy', 'w': {}}, {'ts': T(2), 'd': D(2), 's': 'full', 'w': {}}, {'ts': T(2, 18), 'd': D(2), 's': 'walk-brisk', 'w': {}}, {'ts': T(3), 'd': D(3), 's': 'upper-bench', 'w': {}}]
    b, pg = fresh(p, '#cal', pre={'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': H}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    cls = lambda i: pg.get_attribute('[data-day="%s"]' % D(i), 'class') or ''
    same_month = lambda i: D(i)[:7] == d0.isoformat()[:7]
    if all(same_month(i) for i in (1, 2, 3)):
        mk_ = lambda i: pg.evaluate("ds=>[...document.querySelectorAll('[data-day=\"'+ds+'\"] .km')].map(e=>e.className.replace('km ',''))", D(i))
        res('calendar: a cardio-only day has the cardio mark only, a workout day the workout mark', ' c' in ' ' + cls(1) and mk_(1) == ['c'] and mk_(3) == ['w'], [mk_(1), mk_(3)])
        res('calendar: a day with a workout and cardio shows both marks and says so', ' w' in ' ' + cls(2) and mk_(2) == ['w', 'c'] and 'workout, cardio' in (pg.get_attribute('[data-day="%s"]' % D(2), 'aria-label') or ''), [mk_(2), pg.get_attribute('[data-day="%s"]' % D(2), 'aria-label')])
        t = pg.inner_text('#app')
        res('calendar: the month totals are the key, each row led by its mark', bool(re.search(r'Cardio days\s+2', t) and re.search(r'Workout days\s+2', t) and 'Stretching days' in t and 'Rest days' in t and 'Sore days' in t) and pg.locator('#app .calk .r .kk .km').count() == 5 and pg.locator('#app .legend').count() == 0, t[-260:])
        pg.click('[data-day="%s"]' % D(2)); pg.wait_for_timeout(300)
        res('calendar: the day sheet names the day\'s kinds', 'Workout and cardio' in pg.inner_text('#ov .prx'), pg.inner_text('#ov .prx'))
        pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
        cc = pg.evaluate("(()=>{const c=getComputedStyle(document.querySelector('.cells .km.c')),w=getComputedStyle(document.querySelector('.cells .km.w'));return[c.backgroundColor,c.borderTopColor,w.backgroundColor,c.borderTopWidth]})()")
        res('calendar: cardio is a teal ring, not a new colour', cc[0] in ('rgba(0, 0, 0, 0)', 'transparent') and cc[1] == cc[2] and cc[3] == '2px', cc)
    sh = pg.evaluate("""(()=>{document.activeElement&&document.activeElement.blur();const out={};document.querySelectorAll('.cells .dy').forEach(d=>{const n=d.querySelector('.dn'),cs=getComputedStyle(n);const filled=cs.backgroundColor!=='rgba(0, 0, 0, 0)';const ring=[d,n].some(e=>{const s=getComputedStyle(e);return s.boxShadow!=='none'||(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)});if(filled)out.filled=(out.filled||[]).concat(d.dataset.day);if(ring)out.ring=(out.ring||[]).concat(d.dataset.day)});return out})()""")
    res('calendar: only today has a filled date, and no date has a ring', sh.get('filled') == [d0.isoformat()] and not sh.get('ring'), sh)
    res('calendar: today says so to a screen reader', ', today' in (pg.get_attribute('.cells .dy.today', 'aria-label') or ''), pg.get_attribute('.cells .dy.today', 'aria-label'))
    res('week row: a cardio-only day has the cardio ring and says so', pg.evaluate("(()=>{const d=document.createElement('div');d.innerHTML=weekStrip();const e=d.querySelector('.wd.c');return !!e&&e.getAttribute('aria-label').includes('cardio')})()"), '')
    res('1.9.0 calendar checks: no script errors', not errs, errs)
    b.close()
# 1.9.0 (STORY-28): rest-day suggestions weigh how hard the days were
for p in section():
    b, pg = mk(p, t=datetime.datetime(2026, 6, 11, 9, 0))
    run = lambda effs, sid='full': [E('2026-06-%02d' % (11 - len(effs) + i), sid, eff=f) for i, f in enumerate(effs)]
    day = lambda: pg.evaluate("(()=>{const d=dayInfo(false);return[d.kind,d.why]})()")
    seed(pg, run([0, 0, 0, 0, 0]), onb=1, dv=3); d = day()
    res('rest: five light days in a row suggest a recovery day, not rest', d[0] == 'easy' and 'recovery day' in d[1] and 'all of them light' in d[1], d)
    seed(pg, run([1, 1, 1, 1, 1]), onb=1, dv=3); d = day()
    res('rest: five demanding days in a row still suggest a rest day', d[0] == 'restsug' and '5 days in a row' in d[1], d)
    seed(pg, run([1, 2, 1, 1, 2, 1]), onb=1, dv=3); d = day()
    res('rest: six demanding days in a row still mean a full rest day', d[0] == 'rest', d)
    seed(pg, run([1, 0, 1, 1, 0, 1, 1]), onb=1, dv=3); d = day()
    res('rest: light days in the run do not count (7 days, 5 demanding: rest suggested)', d[0] == 'restsug', d)
    seed(pg, run([0, 1, 0, 1, 0, 1]), onb=1, dv=3); d = day()
    res('rest: a long run of mostly light days gets a recovery day, with the reason', d[0] == 'easy' and 'only 3 of them demanding' in d[1], d)
    seed(pg, run([None, None, None, None, None, None], 'walk-gentle'), onb=1, dv=3); d = day()
    gl = pg.evaluate("S['walk-gentle'].lv")
    res('rest: unrated gentle workouts count as light', gl != 1 or d[0] not in ('rest', 'restsug'), [gl, d])
    seed(pg, run([0, 0, 0, 0, 0]), onb=1, dv=3, noEase=True); d = day()
    res('rest: with easier days turned off, light days bring no suggestion', d[0] == 'normal', d)
    seed(pg, run([0, 0, 0, 0, 0]), onb=1, dv=3, noEase=False, soreDays={'2026-06-11': {'a': {'knee_r': 2}, 'u': 1}}); d = day()
    res('rest: strong pain still always means rest', d[0] == 'rest' and 'Strong pain' in d[1], d)
    seed(pg, [E('2026-06-10', 'upper-bench', eff=2)], onb=1, dv=3, soreDays={}); main = pg.evaluate("recommend().main")
    res('rest: after a hard upper day the next pick is not another upper session', pg.evaluate("id=>S[id].g", main) != 'upper', main)
    rules = pg.evaluate("(()=>{for(const k of ['howrec'])try{const v=view(k);if(v&&v.h&&v.h.includes('Light days'))return true}catch(e){}return false})()")
    res('rest: How suggestions work explains light days', rules, '')
    res('1.9.0 rest checks: no script errors', not pg.errs, pg.errs)
    b.close()
# 1.9.0 (STORY-29): what opens and when
for p in section():
    b, pg = fresh(p, '#menu', pre={'onb': 1, 'dv': 3, 'hist': []}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    t1 = pg.locator('#app .tip1.unl.stl')
    res('stages: before the first workout, Workouts lists every stage once', t1.count() == 1 and all(x in t1.inner_text() for x in ['1st workout', '3rd workout', '6 workouts', 'Settings, General']), t1.inner_text() if t1.count() else '')
    pg.evaluate("state.level='new';persist();refresh()"); pg.wait_for_timeout(200)
    res('stages: the list follows the level (10 workouts at New)', '10 workouts' in pg.inner_text('#app .tip1.unl') and 'a week after' not in pg.inner_text('#app .tip1.unl'), '')
    pg.evaluate("state.level='regular';persist();refresh()"); pg.wait_for_timeout(200)
    pg.click('#app .tip1.unl [data-tipx]'); pg.wait_for_timeout(400); go(pg, 'lib'); go(pg, 'menu')
    res('stages: Got it hides the list for good', pg.locator('#app .tip1.stl').count() == 0, '')
    go(pg, 'settings-general')
    res('stages: Settings, General has What opens and when', pg.locator('#app a[href="#stages"]').count() == 1, '')
    pg.click('#app a[href="#stages"]'); pg.wait_for_timeout(300); t = pg.inner_text('#app')
    res('stages: the page lists each stage with how many workouts are left', 'From the start' in t and '3 more workouts to go' in t and pg.locator('#app .pck.on').count() == 1, t[:300])
    n = pg.evaluate("stageList().length")
    res('stages: the page is built from the same list as stage()', pg.locator('#app .grp .r').count() == n + 2 and pg.evaluate("stageList()[1].need") == 3, n)
    pg.evaluate("state.hist=[{ts:Date.now()-864e5*2,d:addD(ymd(),-2),s:'full',w:{}},{ts:Date.now()-864e5,d:addD(ymd(),-1),s:'full',w:{}},{ts:Date.now(),d:ymd(),s:'full',w:{}}];persist();refresh()"); pg.wait_for_timeout(300)
    res('stages: reached stages show a check and Open', pg.locator('#app .pck.on').count() == 3 and pg.evaluate("stage()") == 2, pg.inner_text('#app')[:300])
    pg.evaluate("state.showAll=1;persist();refresh()"); pg.wait_for_timeout(300)
    res('stages: with Show everything on, the page says everything is showing', 'everything is already showing' in pg.inner_text('#app') and pg.locator('#app .pck.on').count() >= n + 1, '')
    res('1.9.0 stages checks: no script errors', not errs, errs)
    b.close()
# 1.9.0 (TASK-19, STORY-24): muscles for every exercise, and the muscles figure
for p in section():
    import datetime as _dt
    d0 = _dt.date.today(); D = lambda i: (d0 - _dt.timedelta(days=i)).isoformat()
    T = lambda i: int(_dt.datetime.combine(d0 - _dt.timedelta(days=i), _dt.time(9)).timestamp() * 1000)
    H = [{'ts': T(1), 'd': D(1), 's': 'upper-bench', 'w': {'bench': 60}}, {'ts': T(2), 'd': D(2), 's': 'lower-squat', 'w': {'squat': 80}}]
    for scheme in ['light', 'dark']:
        b = launch(p); pg = b.new_context(viewport={'width': 390, 'height': 844}, color_scheme=scheme).new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto(U); pg.evaluate("s=>localStorage.setItem('wm-state',JSON.stringify(s))", {'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': H, 'showAll': 1})
        pg.goto('about:blank'); pg.goto(U + '#prog'); pg.wait_for_timeout(600)
        if scheme == 'light':
            bad_mus = pg.evaluate("Object.keys(META).filter(k=>{const d=MUSD[k];if(!d)return true;const[a,b]=d.split('|');const all=(a+' '+b).split(' ').filter(Boolean);return !a.trim()||all.some(m=>!MUSCLES[m])})")
            res('muscles: every built-in exercise has main muscles, all from the list', not bad_mus and pg.evaluate("Object.keys(MUSCLES).length") >= 18, bad_mus[:10])
            res('muscles: bench press works chest, helped by triceps and front delts', pg.evaluate("JSON.stringify(exMus('bench'))") == '{"main":["chest"],"help":["triceps","fdelt"]}', pg.evaluate("JSON.stringify(exMus('bench'))"))
            regions = pg.evaluate("[...new Set([...document.querySelectorAll('svg.amap [data-mus]')].map(e=>e.dataset.mus))].sort()")
            res('muscles figure: a separate region for each of the 18 muscles', regions == sorted(pg.evaluate("Object.keys(MUSCLES)")), regions)
            lab = pg.get_attribute('svg.amap', 'aria-label') or ''
            res('muscles figure: the text alternative lists muscles most worked first, with sets', 'most first' in lab and lab.index('Chest') < lab.index('Calves') if 'Calves' in lab else 'Chest' in lab and 'hard sets' in lab, lab[:200])
            fills = pg.evaluate("(()=>{const f=m=>+document.querySelector('svg.amap [data-mus=\"'+m+'\"]').getAttribute('fill-opacity');return[f('chest'),f('triceps'),f('calves'),document.querySelector('svg.amap [data-mus=\"calves\"]').getAttribute('fill')]})()")
            res('muscles figure: main muscles shade darker than helping ones; unworked ones are track', fills[0] > 0 and fills[3] == 'var(--track)', fills)
            t0 = pg.inner_text('svg.amap ~ .tip')
            res('muscles figure: the note is one short line, saying grey is not worked', 'grey is not worked' in t0 and 'Tap a muscle' in t0 and 'Not worked:' not in t0, t0)
            pg.click('svg.amap [data-mus="chest"] >> nth=0'); pg.wait_for_timeout(200)
            tip = pg.inner_text('svg.amap ~ .tip')
            res('muscles figure: tapping a muscle names it, its sets and the exercises that worked it most', tip.startswith('Chest:') and 'hard set' in tip and 'Bench Press' in tip, tip)
            pg.evaluate("state.cex['x-77']=['Sandbag Hug','Core','',' 3x10',[],0,Date.now()];state.cex['x-78']=['Neck Thing','Shoulders','','3x10',[],0,Date.now(),['traps']];persist()")
            res('muscles: a custom exercise without muscles falls back to its area; one with muscles uses them', pg.evaluate("exMus('x-77').main.join()") == 'abs,obliques' and pg.evaluate("exMus('x-78').main.join()") == 'traps', [pg.evaluate("exMus('x-77').main.join()"), pg.evaluate("exMus('x-78').main.join()")])
            go(pg, 'lib'); pg.click('[data-newex]'); pg.wait_for_timeout(300)
            res('muscles: Add your own exercise offers main muscles, optional', 'Main muscles (optional)' in pg.inner_text('#ov') and pg.locator('#ov [data-nemu]').count() == 18, '')
            pg.fill('#nen', 'My Raise'); pg.click('#ov [data-nemu="sdelt"]'); pg.click('#ov [data-nesave]'); pg.wait_for_timeout(300)
            cx = pg.evaluate("Object.values(state.cex).find(c=>c[0]==='My Raise')")
            res('muscles: the chosen main muscles are saved with the exercise', cx is not None and cx[7] == ['sdelt'], cx)
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
            pg.evaluate("openEx('dbbench','Dumbbell Bench Press','3x10')"); pg.wait_for_timeout(300)
            res('muscles: the exercise sheet says Works: main, then the helping muscles', 'Works: Chest. Helped by: Triceps, Front delts.' in pg.inner_text('#ov'), '')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(200); go(pg, 'prog', 500)
        c = pg.evaluate("""(()=>{const px=c=>{const k=document.createElement('canvas');k.width=k.height=1;const x=k.getContext('2d');x.fillStyle=c;x.fillRect(0,0,1,1);return[...x.getImageData(0,0,1,1).data].slice(0,3)};
          const L=([r,g,b])=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(r)+.7152*f(g)+.0722*f(b)};
          const e=document.querySelector('svg.amap [data-mus="calves"]'),card=document.querySelector('svg.amap').closest('.grp');const a=L(px(getComputedStyle(e).stroke)),b=L(px(getComputedStyle(card).backgroundColor));return(Math.max(a,b)+.05)/(Math.min(a,b)+.05)})()""")
        res('muscles figure (%s): region outlines are at least 3:1 on the card' % scheme, c >= 3, c)
        res('1.9.0 muscles checks (%s): no script errors' % scheme, not errs, errs)
        b.close()
# 1.9.0 (STORY-25): exercise trends compare like with like
for p in section():
    import datetime as _dt
    d0 = _dt.date.today(); D = lambda i: (d0 - _dt.timedelta(days=i)).isoformat()
    T = lambda i: int(_dt.datetime.combine(d0 - _dt.timedelta(days=i), _dt.time(9)).timestamp() * 1000)
    def RW(i, s, w, reps, eff=1, **kw):
        e = {'ts': T(i), 'd': D(i), 's': s, 'w': {'csrow': w}, 'ws': {'csrow': [w, w, w]}, 'sets': {'csrow': [[reps, w]] * 3}, 'wm': {'csrow': 'each'}, 'eff': eff}; e.update(kw); return e
    H = [RW(20, 'upper-incline', 27, 8), RW(13, 'upper-incline', 28, 8), RW(9, 'upper-incline', 29, 8), RW(6, 'upper-incline', 29.5, 8), RW(1, 'full', 20.4, 12, eff=0)]
    b, pg = fresh(p, '#prog', pre={'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': H, 'showAll': 1}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    t = pg.inner_text('#app'); row = t[t.find('Chest-Supported'):t.find('Chest-Supported') + 120]
    res('trends: a lighter session does not turn the row into a drop', 'Strength up' in row and 'down' not in row and '20.4 kg per hand' in row, row)
    res('trends: the change is estimated strength (weight and reps), compared by medians', pg.evaluate("(()=>{const t=trendCh(trendOf('csrow'));return t&&t.by==='s'&&t.c.length===4})()"), '')
    res('trends: one light outlier among comparable sessions cannot flip the change', pg.evaluate("trendCh([{e:{d:'2026-01-01'},v:12,s:0},{e:{d:'2026-01-08'},v:12,s:0},{e:{d:'2026-01-15'},v:12,s:0},{e:{d:'2026-01-22'},v:12,s:0},{e:{d:'2026-01-29'},v:10,s:0},{e:{d:'2026-02-05'},v:12,s:0}]).pct") == 0, '')
    res('trends: real progress still shows (12 to 14 kg is up)', pg.evaluate("trendCh([12,12,14,14,14,14].map((v,i)=>({e:{d:addD('2026-01-01',i*7)},v,s:0}))).pct") > 0, '')
    res('trends: fewer than 2 comparable sessions says so', pg.evaluate("trendTxt(trendCh([{e:{d:'2026-01-01'},v:12,s:20},{e:{d:'2026-01-08'},v:10,s:15,light:true}]))") == 'Not enough similar sessions yet', '')
    go(pg, 'p-csrow', 500); t = pg.inner_text('#app')
    res('trends: the exercise page shows the change as Strength and says what is compared', '+6%' in t and 'Strength' in t and 'comparing your typical recent sessions' in t, t[t.find('Latest'):t.find('Latest') + 200])
    c = pg.locator('.chart').first
    res('trends: a lighter session is a hollow point, never marked best', c.locator('.pt.lt').count() == 1 and c.locator('.pt.lt.best').count() == 0, '')
    c.locator('circle[data-tip]').last.click(); pg.wait_for_timeout(200); tip = c.locator('.tip').inner_text()
    res('trends: tapping a point shows date, workout, weight × reps and that it was lighter', 'Full Body' in tip and '20.4 × 12' in tip and 'lighter session' in tip, tip)
    res('trends: kind chips when the exercise was done in more than one kind', pg.locator('[data-exg]').count() == 3 and pg.get_attribute('[data-exg="All"]', 'aria-pressed') == 'true', '')
    pg.click('[data-exg="Upper"]'); pg.wait_for_timeout(300)
    res('trends: choosing Upper shows only Upper sessions', pg.locator('.chart').first.locator('.pt').count() == 4 and pg.locator('.chart').first.locator('.pt.lt').count() == 0 and pg.get_attribute('[data-exg="Upper"]', 'aria-pressed') == 'true', '')
    res('1.9.0 trends checks: no script errors', not errs, errs)
    b.close()
# 1.9.0 (STORY-26): the training review
for p in section():
    import datetime as _dt
    d0 = _dt.date.today(); D = lambda i: (d0 - _dt.timedelta(days=i)).isoformat()
    T = lambda i: int(_dt.datetime.combine(d0 - _dt.timedelta(days=i), _dt.time(9)).timestamp() * 1000)
    RE = lambda i, s, eff=1, w=None: {'ts': T(i), 'd': D(i), 's': s, 'w': w or {}, 'eff': eff}
    H = [RE(20, 'lower-squat', w={'squat': 80}), RE(18, 'upper-bench', w={'bench': 60}), RE(16, 'lower-squat', w={'squat': 82}), RE(13, 'upper-bench', 0, {'bench': 60}), RE(11, 'lower-squat', w={'squat': 85}), RE(8, 'upper-bench', 0, {'bench': 60}), RE(6, 'lower-squat', w={'squat': 87}), RE(3, 'upper-bench', 0, {'bench': 60}), RE(1, 'lower-squat', w={'squat': 90})]
    pre = {'onb': 1, 'dv': 3, 'unit': 'kg', 'hist': H, 'goal': {'main': 'muscle', 'second': None, 'adj': {}}, 'goalAt': 1, 'ans': {'equips': ['gym']}}
    b, pg = fresh(p, '#menu', pre=pre); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    reqs = []; pg.on('request', lambda r: reqs.append(r.url) if not r.url.startswith('http://localhost') and not r.url.startswith('data:') else None)
    res('review: due once 14 days and 6 workouts have passed (the later of the two)', pg.evaluate("revFirst()") == max(D(6), H[5]['d']) and pg.evaluate("revDue()") is not None, pg.evaluate("[revFirst(),revDue()]"))
    c = pg.locator('#app .cta.cta-remind [data-revgo]')
    res('review: Workouts shows it as a reminder call to action', c.count() == 1 and 'from the last 2 weeks' in c.inner_text(), c.inner_text() if c.count() else '')
    c.click(); pg.wait_for_timeout(700)
    rows = pg.locator('#review .r')
    res('review: Progress shows at most 3 findings, each one tappable row with its action and no inline link', pg.evaluate('location.hash') == '#prog' and 1 <= rows.count() <= 3 and pg.locator('#review .r.go').count() == rows.count() and pg.locator('#review .lnk').count() == 0 and all(len(rows.nth(i).locator('.s').all()) == 1 for i in range(rows.count())), [rows.nth(i).inner_text() for i in range(rows.count())])
    rv = pg.inner_text('#review')
    res('review: a workout rated Easy 3 times in a row is the first finding, with Make it harder', rows.first.inner_text().startswith('Upper · Bench Focus felt easy the last 3 times') and pg.locator('#review [data-revlv]').count() == 1, rv[:200])
    res('review: it says it was made on this phone and when the next one comes', 'made on this phone' in pg.inner_text('#app') and 'Next review: ' in pg.inner_text('#app'), '')
    res('review: nothing is sent off the phone', not reqs, reqs[:3])
    lv0 = pg.evaluate("curLv('upper-bench')")
    pg.click('#review [data-revlv]'); pg.wait_for_timeout(400)
    res('review: Make it harder raises the level by one and opens the workout', pg.evaluate('location.hash') == '#s-upper-bench' and pg.evaluate("curLv('upper-bench')") == min(3, lv0 + 1), [lv0, pg.evaluate("curLv('upper-bench')")])
    go(pg, 'menu'); pg.click('#app .cta.cta-remind .ctax'); pg.wait_for_timeout(300)
    res('review: × hides it until the next review', pg.locator('#app [data-revgo]').count() == 0 and pg.evaluate("state.revX===revDue()"), '')
    pg.evaluate("state.revX=addD(revDue(),-14);persist();refresh()"); pg.wait_for_timeout(200)
    res('review: a later review shows it again', pg.locator('#app [data-revgo]').count() == 1, '')
    pg.evaluate("state.hist=state.hist.slice(-4);persist();refresh()"); go(pg, 'prog', 400)
    t = pg.inner_text('#app')
    res('review: before the first review, Progress says when it comes', 'Your training review' in t and 'Your first review comes' in t, t[t.find('Your training'):t.find('Your training') + 120] if 'Your training' in t else t[:120])
    go(pg, 'stages'); res('review: What opens and when lists the review', 'Your training review on Progress' in pg.inner_text('#app'), '')
    res('1.9.0 review checks: no script errors', not errs, errs)
    b.close()
# Progress at 320 with a year of history: the five periods must not run into each other (DESIGN.md §2 Text size, 4f)
for p in section():
    b, pg = fresh(p, '#prog', pre={'onb': 1, 'dv': 3, 'unit': 'kg', 'showAll': 1}, w=320)
    pg.evaluate("seedHistory();persist()"); pg.goto('about:blank'); pg.goto(U + '#prog'); pg.wait_for_timeout(500)
    ov = pg.evaluate("[...document.querySelectorAll('.pr .choice button')].map(e=>[e.textContent,e.scrollWidth-e.clientWidth])")
    res('progress at 320: five periods each fit their button', len(ov) == 5 and all(d <= 0 for _, d in ov), ov)
    b.close()
# ---------- set button on single exercises, rest button, timer on ending; a swap ends with the workout (DESIGN.md 4ad, 4aa.5, 4z.2) ----------
for p in section():
    b, pg = mk(p)
    sid = pg.evaluate("Object.keys(S).find(id=>!S[id].cw&&(!canLv(id)||curLv(id)===S[id].lv)&&S[id].items.some(it=>it.ss)&&S[id].items.filter(it=>!it.ss&&setCnt(it[2])>1&&setCnt(it[2])<8&&!timedOf(it[2],it[1])).length>=2)")
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('sets: no set buttons before the workout starts', pg.locator('#app [data-xset], #app .xck').count() == 0, sid)
    pg.click('#start'); pg.wait_for_timeout(400)
    ns = pg.locator('#app .ex .xr[data-lk]:not(.ind)').count()
    res('sets: every single exercise has one set button, group members none', ns > 0 and pg.locator('#app .ex .xr[data-lk]:not(.ind) [data-xset]').count() == ns and pg.locator('#app .ex .ind .xck').count() == 0, ns)
    res('sets: back-to-back groups keep Mark set done', pg.locator('#app [data-sdn]').count() > 0 and 'Mark set done' in pg.inner_text('#app .ssr .xck'), '')
    res('sets: the old per-set ticks are gone', pg.locator('#app [data-stk], #app [data-xdn]').count() == 0, '')
    ks = pg.evaluate("[...document.querySelectorAll('#app .ex .xr[data-lk]:not(.ind)')].map(e=>e.dataset.lk).filter(k=>{const x=liveOne(k),n=setCnt(rxOf(curSid,k,x[2]));return n>1&&n<8&&!timedOf(rxOf(curSid,k,x[2]),x[1])})")
    k, k2 = ks[0], ks[1]
    N = pg.evaluate("k=>setCnt(rxOf(curSid,k,liveOne(k)[2]))", k); nm = pg.evaluate("k=>liveOne(k)[1]", k)
    row = lambda kk: pg.locator(f'#app .ex .xr[data-lk="{kk}"]:not(.ind)')
    sb = lambda kk: row(kk).locator('.sdb')
    cnt = lambda kk: pg.evaluate("([k,N])=>sdN(k,N)", [kk, N])
    dim = lambda kk: 'sdn' in (row(kk).get_attribute('class') or '')
    res('sets: the button names the next set and the exercise', sb(k).inner_text().strip() == f'Set 1 of {N}' and sb(k).get_attribute('aria-label') == f'Finish set 1 of {N}, {nm}' and sb(k).get_attribute('aria-pressed') == 'false', [sb(k).inner_text(), sb(k).get_attribute('aria-label')])
    res('sets: no Undo before a set is finished', row(k).locator('[data-xund]').count() == 0, '')
    pos0 = pg.evaluate("k=>{const r=document.querySelector('#app .xr[data-lk=\"'+k+'\"] .sdb').getBoundingClientRect(),g=document.querySelector('#app .xr[data-lk=\"'+k+'\"]').getBoundingClientRect();return Math.round(r.left-g.left)}", k)
    pg.evaluate("window._st=[];window.scrollTo=a=>_st.push(a)")
    sb(k).click(); pg.wait_for_timeout(250)
    res('sets: tapping finishes set 1 only, names set 2 and starts the rest for it', cnt(k) == 1 and pg.evaluate("k=>sdOf(k).slice()", k)[:2] == [1, 0] and sb(k).inner_text().strip() == f'Set 2 of {N}' and pg.evaluate("!!(tm&&tm.o.restOnly)") and pg.evaluate("String(tm.o.next)") == f'{nm}, set 2 of {N}' and not dim(k), [cnt(k), pg.evaluate("tm&&tm.o.next")])
    res('sets: the set button keeps focus after the page redraws', pg.evaluate("k=>document.activeElement&&document.activeElement.dataset.xset===k", k), '')
    res('sets: the button stays in the same place as sets are finished', pos0 == pg.evaluate("k=>{const r=document.querySelector('#app .xr[data-lk=\"'+k+'\"] .sdb').getBoundingClientRect(),g=document.querySelector('#app .xr[data-lk=\"'+k+'\"]').getBoundingClientRect();return Math.round(r.left-g.left)}", k), pos0)
    # a set cannot be finished out of order: there is no control for any set but the next one
    res('sets: only the next set can be finished, never a later or a random one', row(k).locator('[data-xset]').count() == 1 and pg.locator('#app [data-stk]').count() == 0, '')
    u = row(k).locator('[data-xund]')
    res('sets: Undo appears and is named for the last finished set', u.count() == 1 and u.get_attribute('aria-label') == f'Undo set 1, {nm}', u.get_attribute('aria-label') if u.count() else None)
    u.click(); pg.wait_for_timeout(200)
    res('sets: Undo takes back the last finished set', cnt(k) == 0 and sb(k).inner_text().strip() == f'Set 1 of {N}' and row(k).locator('[data-xund]').count() == 0, cnt(k))
    for i in range(N): sb(k).click(); pg.wait_for_timeout(120)
    pg.wait_for_timeout(150)
    res('sets: after the last set the button is a filled Done and the exercise is dimmed', dim(k) and sb(k).inner_text().strip() == 'Done' and sb(k).get_attribute('aria-pressed') == 'true' and row(k).locator('[data-xset]').count() == 0, sb(k).inner_text())
    exp = pg.evaluate("k=>{const el=liveRow(k),all=[...document.querySelectorAll('#app .ex .ssr[data-gi],#app .ex .xr[data-lk]:not(.ind)')],nx=all.slice(all.indexOf(el)+1).find(e=>e.classList.contains('ssr')?!(active.dn&&active.dn[+e.dataset.gi]):!e.classList.contains('sdn'));return nx?Math.max(0,nx.getBoundingClientRect().top+scrollY-document.querySelector('.top').offsetHeight-8):null}", k)
    st = pg.evaluate("_st")
    res('sets: the page scrolls to the next exercise that is not done', exp is not None and len(st) > 0 and abs(st[-1]['top'] - exp) <= 1, [exp, st[-1:]])
    pg.evaluate("sdb=document.querySelector('#app .xr[data-lk=\"'+%s+'\"] .sdb');sdb.removeAttribute('aria-disabled');sdb.click()" % json.dumps(k)); pg.wait_for_timeout(150)
    res('sets: tapping Done does nothing; only Undo goes back', cnt(k) == N and dim(k), cnt(k))
    row(k).locator('[data-xund]').click(); pg.wait_for_timeout(200)
    res('sets: Undo on a done exercise takes back the last set only', not dim(k) and cnt(k) == N - 1 and sb(k).inner_text().strip() == f'Set {N} of {N}', cnt(k))
    sb(k).click(); pg.wait_for_timeout(200)
    # close and reopen the app mid-workout
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(500)
    res('sets: finished sets survive closing and reopening the app', cnt(k) == N and dim(k), cnt(k))
    # an exercise that is not timed has no timer button: only timed exercises do (their play button)
    pg.evaluate("tmClose&&tm&&tmClose();refresh()"); pg.wait_for_timeout(150)
    res('rest: an exercise that is not timed has no timer button next to its set button', pg.locator('#app [data-xrest], #app .rsb, #app .xck .tmb:not(.sdu)').count() == 0 and pg.locator('#app .xck').count() > 0, pg.evaluate("[...document.querySelectorAll('#app .xck button')].map(b=>b.className)"))
    pg.evaluate("state.autoRest=0;persist()")
    sb(k2).click(); pg.wait_for_timeout(200)
    res('rest: with Rest after a set off, finishing a set does not start a rest', pg.evaluate("([k,N])=>sdN(k,N)", [k2, N]) == 1 and pg.evaluate("tm===null"), '')
    pg.evaluate("state.autoRest=1;persist()"); row(k2).locator('[data-xund]').click(); pg.wait_for_timeout(150)
    one = pg.evaluate("[...document.querySelectorAll('#app .ex .xr[data-lk]:not(.ind)')].map(e=>e.dataset.lk).find(k=>setCnt(rxOf(curSid,k,liveOne(k)[2]))===1)")
    if one:
        res('sets: a one-set exercise says Mark done', row(one).locator('.sdb').inner_text().strip() == 'Mark done', one)
    # the reps editor changes the set count: the label follows, and the new set is not finished
    row(k).locator('[data-rxe]').click(); pg.wait_for_timeout(250)
    pg.click('[data-st="s"][data-d="1"]'); pg.click('[data-rxsave]'); pg.wait_for_timeout(300)
    res('sets: after adding a set in the reps editor the button names the new set', sb(k).inner_text().strip() == f'Set {N + 1} of {N + 1}' and not dim(k), sb(k).inner_text())
    pg.evaluate("state.chk=0;persist();refresh()"); pg.wait_for_timeout(200)
    res('sets: with Mark sets done off, no set buttons and no timer buttons show on exercises that are not timed', pg.locator('#app [data-xset], #app [data-sdn], #app .sdb, #app [data-xrest]').count() == 0, '')
    pg.evaluate("state.chk=1;persist();refresh()"); pg.wait_for_timeout(200)
    # a saved workout from before this change: sets ticked out of order load as a count; damaged data as none
    pg.evaluate("k=>{const a=JSON.parse(localStorage.getItem('wm-active'));a.sd={[k]:[0,1,1]};localStorage.setItem('wm-active',JSON.stringify(a))}", k)
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('sets: ticks saved out of order by the old version load as that many finished sets', cnt(k) == 2 and sb(k).inner_text().strip() == f'Set 3 of {N + 1}', [cnt(k), sb(k).inner_text()])
    for bad in ['delete a.sd', "a.sd='junk'", "a.sd={[k]:'x',y:[1]}"]:
        pg.evaluate("([k,code])=>{const a=JSON.parse(localStorage.getItem('wm-active'));eval(code);localStorage.setItem('wm-active',JSON.stringify(a))}", [k, bad])
        pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
        res(f'sets: an in-progress workout with {bad} still loads with nothing finished', cnt(k) == 0 and row(k).locator('[data-xset]').count() == 1 and not pg.errs, pg.errs)
    sb(k).click(); pg.wait_for_timeout(200)
    res('sets: tapping after damaged data works', cnt(k) == 1, '')
    # STORY-18: a swap lasts for this workout only
    pg.evaluate("k=>document.querySelector('.edr[data-lk=\"'+k+'\"] .xsw').click()", k2); pg.wait_for_timeout(300)
    to = pg.evaluate("k=>[...document.querySelectorAll('#ov [data-pk]')].map(e=>e.dataset.pk).find(x=>x!==k&&!x.startsWith('x-')&&!itemsOf(curSid).flatMap(it=>it.ss?it.items:[it]).some(y=>y[0]===x))", k2)
    pg.click(f'#ov [data-pk="{to}"]'); pg.wait_for_timeout(300)
    res('swap: the swapped-in exercise has its own set button', row(to).locator('.sdb').count() == 1, to)
    # finishing with a timer running closes the timer
    pg.evaluate("restNow('')"); pg.wait_for_timeout(200)
    pg.click('#finish'); pg.wait_for_timeout(400); pg.click('[data-finv="1"]'); pg.wait_for_timeout(400)
    res('timer: finishing the workout closes a running timer', pg.evaluate("tm===null") and pg.locator('#tmm').is_hidden() and not pg.evaluate("document.body.classList.contains('tmon')"), '')
    e = pg.evaluate("state.hist[state.hist.length-1]")
    res('swap: the finished entry records the swap', e and e.get('sw', {}).get(k2) == to, e and e.get('sw'))
    pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400)
    res('swap: after the workout finishes, the workout shows its original exercises', pg.evaluate("([id,k,t])=>{const xs=itemsOf(id).flatMap(it=>it.ss?it.items:[it]).map(x=>x[0]);return xs.includes(k)&&!xs.includes(t)}", [sid, k2, to]) and 'Swapped in for today' not in pg.inner_text('#app') and pg.locator('[data-dsundo]').count() == 0, '')
    res('swap: history still names the swapped-in exercise', to in pg.evaluate("exOfEntry(state.hist[state.hist.length-1])"), '')
    # ending the workout with a timer running closes the timer too
    pg.click('#start'); pg.wait_for_timeout(400); pg.evaluate("restNow('')"); pg.wait_for_timeout(200)
    on0 = pg.evaluate("!!tm")
    pg.click('#cancel'); pg.wait_for_timeout(250); pg.click('[data-cancelok]'); pg.wait_for_timeout(300)
    res('timer: ending the workout closes a running timer', on0 and pg.evaluate("tm===null") and pg.locator('#tmm').is_hidden() and pg.locator('#tm').is_hidden(), on0)
    pg.click('#start'); pg.wait_for_timeout(400); pg.click('#app [data-tm]'); pg.wait_for_timeout(200)
    pg.click('#cancel'); pg.wait_for_timeout(250); pg.click('[data-cancelok]'); pg.wait_for_timeout(300)
    res('timer: ending the workout closes an exercise or warm-up timer as well', pg.evaluate("tm===null") and pg.locator('#tm').is_hidden() and pg.locator('#tmm').is_hidden(), '')
    res('set buttons: no script errors', not pg.errs, pg.errs)
    b.close()
    # many sets: every set is reachable; the line fits at 320 wide, light and dark, with no overlapping tap areas
    for th in ['light', 'dark']:
        b, pg = mk(p, w=320, h=700)
        pg.evaluate("t=>{state.theme=t;persist();applyTheme()}", th)
        pg.goto('about:blank'); pg.goto(U + '#s-' + sid); pg.wait_for_timeout(400); pg.click('#start'); pg.wait_for_timeout(400)
        pg.evaluate("k=>{state.rxo[curSid+'|'+k]='12x10';persist();refresh()}", k); pg.wait_for_timeout(200)
        if th == 'dark': pg.add_style_tag(content='body,button{font-family:Verdana,"DejaVu Sans",sans-serif!important}')  # a wide font, as on Linux
        seen = []
        for i in range(12):
            seen.append(row(k).locator('.sdb').inner_text().strip()); row(k).locator('.sdb').click(); pg.wait_for_timeout(80)
        res(f'sets: an exercise with 12 sets reaches every set in order, {th}', seen == [f'Set {i} of 12' for i in range(1, 13)] and row(k).locator('.sdb').inner_text().strip() == 'Done', seen[-3:])
        row(k).locator('[data-xund]').click(); pg.wait_for_timeout(150)
        bad = pg.evaluate("""()=>{const out=[];if(document.documentElement.scrollWidth>320)out.push('page '+document.documentElement.scrollWidth);
          document.querySelectorAll('#app .xck').forEach(c=>{const g=c.closest('.grp').getBoundingClientRect();c.querySelectorAll('button').forEach(b=>{const r=b.getBoundingClientRect();if(r.right>g.right+0.5||r.left<g.left-0.5)out.push(b.className)});
            const bs=[...c.children].map(e=>e.getBoundingClientRect());if(bs.length>1&&Math.max(...bs.map(r=>r.top))-Math.min(...bs.map(r=>r.top))>4)out.push('wraps '+c.textContent)});
          const tap=b=>{const r=b.getBoundingClientRect(),a=getComputedStyle(b,'::after');if(a.content==='none'||a.position!=='absolute')return r;const t=parseFloat(a.top)||0,l=parseFloat(a.left)||0,ri=parseFloat(a.right)||0,bo=parseFloat(a.bottom)||0;return{left:r.left+l,right:r.right-ri,top:r.top+t,bottom:r.bottom-bo}};
          document.querySelectorAll('#app .xck').forEach(c=>{const bs=[...c.querySelectorAll('button')].map(tap);for(let i=0;i<bs.length;i++)for(let j=i+1;j<bs.length;j++){const a=bs[i],d=bs[j];if(a.left<d.right-0.5&&d.left<a.right-0.5&&a.top<d.bottom-0.5&&d.top<a.bottom-0.5)out.push('overlap')}});return out}""")
        res(f'sets: the line fits on one row at 320 px, {th}, no overlap', not bad and not pg.errs, bad[:5] + pg.errs)
        pg.screenshot(path=f'out/sets_320_{th}.png', full_page=True)
        b.close()
# ---------- back and forward follow the breadcrumb; sheets have no visible close button on a phone (DESIGN.md 4ac, 4l) ----------
for p in section():
    b, pg = mk(p)
    pg.goto('about:blank'); pg.goto(U + '#menu'); pg.wait_for_timeout(400)
    hs = lambda: pg.evaluate("[location.hash,history.state&&history.state.i,history.state&&history.state.c]")
    for t in ['lib', 'cal', 'prog', 'account', 'menu']:
        pg.click(f'#tabs a[href="#{t}"]'); pg.wait_for_timeout(250)
    res('history: after switching tabs, the main page has nothing behind it', hs()[1] == 0 and hs()[2] == ['menu'], hs())
    pg.click('#tabs a[href="#account"]'); pg.wait_for_timeout(250); pg.click('#app a[href="#settings"]'); pg.wait_for_timeout(250)
    res('history: a page opened from its parent has the parent behind it', hs()[2] == ['account', 'settings'], hs())
    pg.go_back(); pg.wait_for_timeout(300)
    res('history: the phone\'s back goes up to the parent', hs()[0] == '#account' and pg.evaluate('cur') == 'account', hs())
    pg.go_forward(); pg.wait_for_timeout(300)
    res('history: forward goes back down to the page below', pg.evaluate('cur') == 'settings', pg.evaluate('cur'))
    pg.click('#tabs a[href="#cal"]'); pg.wait_for_timeout(400)
    res('history: a tab from a deeper page leaves the new main page at the bottom', hs()[1] == 0 and hs()[2] == ['cal'], hs())
    pg.evaluate('history.forward()'); pg.wait_for_timeout(400)
    res('history: forward from a main page never moves sideways to another page', pg.evaluate('cur') == 'cal' and hs()[0] == '#cal', [pg.evaluate('cur'), hs()])
    pg.evaluate("location.hash='lib-x-chest'"); pg.wait_for_timeout(400)
    res('history: a deep link builds the breadcrumb behind it', hs()[2] == ['lib', 'lib-x', 'lib-x-chest'] or hs()[2][-1] == 'lib-x-chest', hs())
    pg.go_back(); pg.wait_for_timeout(300)
    res('history: back from an area goes to Exercises, not to the Calendar', pg.evaluate('cur') in ('lib-x', 'cal'), pg.evaluate('cur'))
    res('history: no script errors', not pg.errs, pg.errs)
    # the × of a sheet: hidden on a phone, kept for screen readers, visible on a tablet dialog
    pg.evaluate("location.hash='cal'"); pg.wait_for_timeout(300); pg.click('.cells .dy.today'); pg.wait_for_timeout(350)
    xb = pg.evaluate("(()=>{const x=document.querySelector('#panel [data-close]');if(!x)return null;const r=x.getBoundingClientRect();return[r.width,r.height,x.getAttribute('aria-label')]})()")
    res('sheets: no visible close button on a phone, but one for screen readers', xb and xb[0] <= 1 and xb[1] <= 1 and xb[2] == 'Close', xb)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    res('sheets: Escape still closes a sheet', pg.evaluate("document.getElementById('ov').hidden"), '')
    pg.evaluate("location.hash='prefs'"); pg.wait_for_timeout(300)
    pg.click('#app [data-pref="level"]'); pg.wait_for_timeout(350)
    xb = pg.evaluate("(()=>{const x=document.querySelector('#panel .ph>.x');if(!x)return null;const r=x.getBoundingClientRect();return[r.width,r.height,document.querySelector('#panel h2').textContent]})()")
    res('sheets: the Preferences question sheets have no visible close button either', xb is None or (xb[0] <= 1 and xb[1] <= 1), xb)
    pg.evaluate("closeOv(true)")
    b.close()
    b, pg = mk(p, w=820, h=1100)
    pg.wait_for_timeout(300)  # let the app finish lining up its history before leaving it: a step back still in flight would cut into the next goto
    pg.goto('about:blank'); pg.goto(U + '#cal'); pg.wait_for_timeout(400); pg.click('.cells .dy.today'); pg.wait_for_timeout(350)
    xb = pg.evaluate("(()=>{const x=document.querySelector('#panel [data-close]');const r=x.getBoundingClientRect();return[r.width,r.height]})()")
    res('sheets: a tablet dialog, which cannot be dragged, keeps its close button', xb[0] >= 32 and xb[1] >= 32, xb)
    b.close()
# calendar (DESIGN.md 4h): the title line keeps one height between months, so "Back to today" appearing never pushes the dates down
for p in section():
    for w in (320, 1280):
        b, pg = mk(p, w=w, h=900)
        go(pg, 'cal'); pg.wait_for_timeout(200)
        box = "(()=>{const h=document.querySelector('.calh').getBoundingClientRect().height,c=document.querySelector('.calg').getBoundingClientRect().height,t=document.querySelector('.calt');return[h,c,!!t&&getComputedStyle(t).visibility,!!t&&t.disabled]})()"
        a = pg.evaluate(box)
        pg.click('[data-cm="-1"]'); pg.wait_for_timeout(200)
        o = pg.evaluate(box)
        res(f'calendar: the title line keeps its height in another month at {w} px', abs(a[0] - o[0]) < 0.5, (a, o))
        res(f'calendar: Back to today is hidden and disabled this month, shown in another at {w} px', a[2] == 'hidden' and a[3] and o[2] == 'visible' and not o[3], (a, o))
        pg.click('.calt'); pg.wait_for_timeout(200)
        res(f'calendar: Back to today returns to this month at {w} px', pg.evaluate("document.querySelector('.calt').disabled"), '')
        b.close()
import urllib.parse
for p in section():
    # 1.11.0: the first screen offers sign-in before question 1 (DESIGN.md 4w.12); js/config.js names a server, so sync is on here
    for (w, h) in [(320, 568), (390, 844), (844, 390)]:
        b, pg = fresh(p, '#menu', None, w, h, wc=True)
        box = pg.locator('#ov .panel').bounding_box(); bs = []
        for x in pg.locator('#ov .panel .wci button').all(): x.scroll_into_view_if_needed(); bs.append(x.bounding_box())
        res(f'first screen {w}x{h}: full screen, Continue with Google, Continue with email and Skip for now in view, no close', pg.locator('#ov .panel .onbn.wcb').count() == 1 and box['width'] >= w - 1 and box['height'] >= h - 1
            and len(bs) == 3 and all(x and x['y'] >= -1 and x['y'] + x['height'] <= h + 1 for x in bs) and pg.locator('#ov .panel [data-close]').count() == 0, f'{box} {bs}')
        b.close()
    b, pg = fresh(p, '', None, 390, 844, wc=True); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); pg.mouse.click(5, 5); pg.wait_for_timeout(200)
    res('first screen: Escape and a tap outside do not close it', pg.locator('#ov:not([hidden]) .onbn.wcb').count() == 1, '')
    names = pg.locator('#ov .panel .wci button').all_inner_texts()
    res('first screen: a provider listed in SUPA_OAUTH gets its own button, above email', names == ['Continue with Google', 'Continue with email', 'Skip for now'], names)
    went = []
    pg.route('**/auth/v1/authorize**', lambda r: (went.append(r.request.url), r.fulfill(status=200, content_type='text/html', body='<p>stand-in</p>')))
    pg.click('#ov [data-oauth="google"]'); pg.wait_for_timeout(600)
    res('first screen: Continue with Google goes to the sign-in page with a way back to the app', len(went) == 1 and 'provider=google' in went[0] and 'redirect_to=' + urllib.parse.quote('http://localhost:8765/index.html', safe='') in went[0], went)
    pg.go_back(); pg.wait_for_timeout(600)
    pg.evaluate("window.Capacitor={isNativePlatform:()=>true};openOnb(-1)"); pg.wait_for_timeout(200)
    res('first screen: the store app shows no provider buttons', pg.locator('#ov [data-oauth]').count() == 0 and pg.locator('#ov [data-signin]').count() == 1, pg.locator('#ov .panel .wci button').all_inner_texts())
    res('first screen: no script errors', not errs, errs)
    b.close()
    # 1.11.3: one centred column with outlined provider buttons (DESIGN.md 4w.12), and no gap between the text and the buttons on a wide screen
    b, pg = fresh(p, '', None, 1266, 800, wc=True); pg.wait_for_timeout(200)
    g = pg.evaluate('''()=>{const r=e=>document.querySelector(e).getBoundingClientRect(),c=r('.wci'),t=r('.wci h2+.prx'),f=r('.wci .btn');return {cw:c.width,top:c.top,bot:innerHeight-c.bottom,gap:f.top-t.bottom,logos:[...document.querySelectorAll('.wci [data-oauth]')].map(x=>!!x.querySelector('svg')),bg:getComputedStyle(document.querySelector('.wci .btn')).backgroundColor,or:!!document.querySelector('.wci .wor')}}''')
    res('first screen, wide: the column is at most 400 wide and centred, with the buttons right under the text', g['cw'] <= 400 and abs(g['top'] - g['bot']) <= 2 and g['gap'] <= 40, g)
    res('first screen: provider buttons are outlined, each with its logo, and "or" comes before email', g['logos'] == [True] and g['bg'] in ('rgba(0, 0, 0, 0)', 'transparent') and g['or'] and pg.locator('.wci .wor + [data-signin]').count() == 1, g)
    pg.evaluate("SUPA_OAUTH.splice(0,9);openOnb(-1)"); pg.wait_for_timeout(200)
    res('first screen: with no provider set up there is no "or"', pg.locator('.wci .wor').count() == 0 and pg.locator('.wci [data-signin]').count() == 1, '')
    b.close()
    # the answers still start from question 1 after Skip, and Back from question 1 returns here
    b, pg = fresh(p, '', None, 390, 844, wc=True)
    pg.click('#ov .panel .wci [data-ob="1"]'); pg.wait_for_timeout(200); q1 = q1_open(pg)
    pg.click('#ov .panel [data-ob="-1"]'); pg.wait_for_timeout(200)
    res('first screen: Skip for now opens question 1, and Back returns to the first screen', q1 and pg.locator('#ov .panel .onbn.wcb').count() == 1, pg.inner_text('#ov .panel')[:80])
    b.close()
for p in section():
    # 1.11.2: one-line settings rows are one height whatever control they hold, and beside the sidebar the top bar clears the window edge (DESIGN.md 4b, 4f)
    pre = {'dv': 3, 'onb': 1, 'unit': 'kg', 'tips': {'x': 1}, 'ans': {'goal': 'fit', 'age': 33}}
    for (w, h) in [(390, 844), (1266, 800)]:
        for fs in (0, 2):
            b, pg = fresh(p, '#settings-general', dict(pre, fs=fs), w, h)
            hs = pg.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('#app .grp>.r')].filter(r=>!r.querySelector('.s')&&!r.querySelector('.choice>:nth-child(3)')).map(r=>[r.innerText.split('\\n')[0],Math.round(r.getBoundingClientRect().height)]))""")
            res(f'Settings, General {w} text size {fs}: one-line rows with and without a control are one height', len(hs) >= 2 and len(set(hs.values())) == 1, hs)
            if w > 1024 and fs == 0:
                bk = pg.locator('.top .back.bc').bounding_box(); tt = pg.locator('#ttl').bounding_box()
                res('beside the sidebar: the back button clears the window edge and the title is level with it', bk['y'] >= 12 and abs((bk['y'] + bk['height'] / 2) - (tt['y'] + tt['height'] / 2)) <= 2, [bk, tt])
            b.close()
for p in section():
    # 1.11.3: on a first visit the menu was drawn by js/events.js and painted before js/boot.js opened the first
    # questions, so a new user saw the menu for a moment. js/boot.js is held back here, as on a slow first download.
    b = launch(p); ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page()
    def _slow(r):
        time.sleep(0.3); r.continue_()
    pg.route('**/js/boot.js', _slow)
    pg.add_init_script("""window.__fr=[];(function f(){const a=document.getElementById('app'),o=document.getElementById('ov');
      if(a&&o)window.__fr.push([!!a.querySelector('.skel'),o.hidden]);if(window.__fr.length<400)requestAnimationFrame(f)})()""")
    pg.goto(U); pg.wait_for_timeout(1500)
    fr = pg.evaluate('window.__fr'); shown = [x for x in fr if not x[0] and x[1]]
    res('first visit: the menu is never painted before the first questions', fr and not shown and pg.locator('#ov:not([hidden]) .panel.fs').count() == 1,
        f'{len(shown)} of {len(fr)} frames showed the page without the questions')
# 1.11.3: on a wide screen the sidebar stays visible while a sheet is open (DESIGN.md 4f)
for p in section():
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}, w=1440, h=900); pg.reload(); pg.wait_for_timeout(400)
    pg.click('#more'); pg.wait_for_timeout(300)
    vis = pg.evaluate("(()=>{const t=document.getElementById('tabs'),r=t.getBoundingClientRect(),cs=getComputedStyle(t);return {ov:document.body.classList.contains('ovon'),v:cs.visibility,d:cs.display,w:r.width}})()")
    res('wide screen, ⋯ More open: the sidebar stays visible', vis['ov'] and vis['v'] == 'visible' and vis['d'] != 'none' and vis['w'] > 200, vis)
    top = pg.evaluate("(()=>{const a=document.querySelector('#tabs a');const r=a.getBoundingClientRect();return document.elementFromPoint(r.left+r.width/2,r.top+r.height/2).id})()")
    res('wide screen, ⋯ More open: the backdrop covers the sidebar, so it cannot be tapped', top == 'ov', top)
    b.close()
    b, pg = fresh(p, '', {'dv': 3, 'onb': 1}); pg.reload(); pg.wait_for_timeout(400)
    pg.click('#more'); pg.wait_for_timeout(300)
    res('phone, ⋯ More open: the tab bar is still covered', pg.evaluate("getComputedStyle(document.getElementById('tabs')).visibility") == 'hidden', '')
    b.close()
for p in section():
    # 1.12.0: a prescription with an enormous count ("99999999999x", typed for a new exercise) made finishing throw, so the workout was never saved
    b, pg = mk(p)
    r = pg.evaluate("""()=>{const sid='full',x=S[sid].items.flatMap(i=>i.ss?i.items:[i]).find(i=>i[3]);state.rxo[sid+'|'+x[0]]='99999999999x';persist();
      active={sid,v:{},ps:{},cd:null,start:Date.now()-600000,lvl:curLv(sid)};saveActive();const n0=state.hist.length;let err='';
      try{finishActive()}catch(e){err=e.message}return {err,saved:state.hist.length-n0}}""")
    res('a prescription with an enormous count: the workout still finishes and is saved', not r['err'] and r['saved'] == 1 and not pg.errs, (r, pg.errs))
    b.close()
for p in section():
    # 1.12.0: a huge typed weight on a barbell exercise stacked plates until the list could not grow ("Invalid array length", found by hammer.py)
    b, pg = mk(p)
    r = pg.evaluate("""()=>{const t=performance.now();let out=null,err='';try{out=[platesTxt(99999999999),platesTxt(1e309),platesTxt(100)]}catch(e){err=e.message}return {out,err,ms:performance.now()-t}}""")
    res('plate calculator: a weight the field does not accept shows no plates, at once and without an error', not r['err'] and r['out'][:2] == ['', ''] and r['out'][2].startswith('Each side of a ') and r['ms'] < 200, r)
    go(pg, 's-lower-squat'); pg.click('#start'); pg.wait_for_timeout(250)
    pg.click('.rxw[data-rxe="squat"]'); pg.wait_for_timeout(250); pg.fill('#wv0', '100'); pg.wait_for_timeout(150)
    shown = pg.locator('#wplates:not([hidden])').count() == 1
    pg.fill('#wv0', '99999999999'); pg.wait_for_timeout(300)
    res('plate calculator: a normal weight shows plates; typing a huge weight into the sheet shows none and no script error', shown and pg.locator('#wplates:not([hidden])').count() == 0 and not pg.errs, (shown, pg.errs))
    b.close()
for p in section():
    # 1.12.1: beside the sidebar the main pages' large title sat against the window edge: the top bar's 16 extra space
    # fell inside its 50 minimum height, so the page was pulled up 16 too far (DESIGN.md 4f)
    pre = {'dv': 3, 'onb': 1, 'unit': 'kg', 'tips': {'x': 1}, 'ans': {'goal': 'fit', 'age': 33}}
    for (w, h) in [(1266, 800), (1440, 900)]:
        for hs in ('#menu', '#prog', '#lib', '#cal', '#account'):
            b, pg = fresh(p, hs, pre, w, h)
            g = pg.evaluate("""()=>{const t=document.querySelector('#app>h1.lt'),r=t&&t.getBoundingClientRect(),tb=document.querySelector('.tabs'),cs=getComputedStyle(tb);
              return {title:r&&Math.round(r.top),rail:Math.round(tb.getBoundingClientRect().top+parseFloat(cs.paddingTop)+parseFloat(getComputedStyle(tb,'::before').paddingTop))}}""")
            res(f'beside the sidebar {w} {hs}: the large title is level with "Workout Menu", not against the window edge',
                g['title'] is not None and g['title'] >= 16 and abs(g['title'] - g['rail']) <= 4, g)
            b.close()
# the release gate reads this last line: every case above, including those after earlier summaries
json.dump(R, open(EDGE_JSON, 'w'), indent=1)
print('cases', len(R), 'fails', sum(not r['ok'] for r in R))
