"""Backup and stored-data compatibility (CLAUDE.md: never break existing users' data).
Checks readBackup against the current format, the older `history` format and malformed input,
and that stored state missing newer fields still loads with defaults.
Needs the server on port 8765. Prints PASS/FAIL lines and 'cases N fails M'."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); from onb import finish_onb
import os; os.makedirs('out', exist_ok=True)
import json
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/index.html'
R = []
def res(name, ok, detail=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + name, '|', str(detail)[:300], flush=True)

def page(p):
    b = p.chromium.launch(args=['--no-sandbox'])
    pg = b.new_context(viewport={'width': 390, 'height': 844}).new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append(str(e)[:300]))
    pg.goto(U); pg.evaluate('localStorage.clear()'); pg.goto(U); pg.wait_for_timeout(250); finish_onb(pg)
    return b, pg

def state(pg): return pg.evaluate("JSON.parse(localStorage.getItem('wm-state'))")

def seed(pg, **kw):
    pg.evaluate("kw=>{const s=JSON.parse(localStorage.getItem('wm-state'));Object.assign(s,kw);localStorage.setItem('wm-state',JSON.stringify(s))}", kw)
    pg.reload(); pg.wait_for_timeout(250)

def restore(pg, txt):
    """Restore through the UI (paste), as a user would. Returns the confirm text or the error message."""
    pg.evaluate("location.hash='data'"); pg.wait_for_timeout(250)
    pg.click('[data-restore]'); pg.wait_for_timeout(200)
    pg.fill('#rst', txt); pg.click('[data-rspaste]'); pg.wait_for_timeout(200)
    if pg.locator('[data-rsok]').count():
        msg = pg.inner_text('.confirm p'); pg.click('[data-rsok]'); pg.wait_for_timeout(1200); return msg
    return pg.inner_text('#rsm')

def ent(ts, d, s='full'): return dict(ts=ts, d=d, s=s, w={}, done={}, eff=1)

with sync_playwright() as p:
    # 1. readBackup rejects malformed input without throwing
    b, pg = page(p)
    bad = ['', 'null', '[]', '42', '"text"', '{}', '{"app":"workout-menu"}', '{"app":"workout-menu","state":{}}',
           '{"app":"workout-menu","state":{"hist":{}}}', '{"history":{}}', '{"app":"workout-menu","state":{"hist":[', 'not json']
    out = pg.evaluate("xs=>xs.map(x=>{try{return readBackup(x)===null?'null':'accepted'}catch(e){return'threw '+e.message}})", bad)
    res('malformed backups are rejected, never thrown', all(o == 'null' for o in out), dict(zip(bad, out)))
    msg = restore(pg, '{"history":"x"}')
    res('malformed backup pasted: explained to the user, data untouched', 'not a Workout Menu backup' in msg and not pg.errs, msg)
    b.close()

    # 2. current format round trip keeps every key
    b, pg = page(p)
    seed(pg, hist=[ent(1781000000000, '2026-06-09'), ent(1781100000000, '2026-06-10', 'core')],
         rd={'2026-06-08': 1}, unit='lb', rest=30, body={'2026-06-01': {'w': 80, 'u': 1}}, goal='strength', goalAt=5)
    before = state(pg)
    pg.evaluate("location.hash='data'"); pg.wait_for_timeout(250); pg.click('[data-export]'); pg.wait_for_timeout(250)
    with pg.expect_download() as dl: pg.click('[data-dl]')
    bk = open(dl.value.path(), encoding='utf-8').read(); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    o = json.loads(bk)
    res('backup file has app, format, version and exported date', o['app'] == 'workout-menu' and o['format'] == 1 and o['version'] and o['exported'], {k: o.get(k) for k in ('app', 'format', 'version', 'exported')})
    seed(pg, hist=[], rd={}, unit='kg', rest=15, body={}, goal=None)
    msg = restore(pg, bk)
    after = state(pg)
    lost = [k for k in before if k not in ('backupAt', 'tips') and before[k] != after.get(k)]
    res('current-format restore brings back every stored field', not lost and '2 workouts' in msg, f'changed={lost} msg={msg!r}')
    res('restore records the backup date', after.get('backupAt') == int(__import__('datetime').datetime.fromisoformat(o['exported'].replace('Z', '+00:00')).timestamp() * 1000), after.get('backupAt'))
    pg.evaluate("location.hash='menu'"); pg.wait_for_timeout(250)
    res('app still works after restore', not pg.errs and 'Workouts' in pg.inner_text('#app'), pg.errs)
    b.close()

    # 3. older `history` format merges into what is on the phone, without duplicates
    b, pg = page(p)
    seed(pg, hist=[ent(1781000000000, '2026-06-09')], rd={'2026-06-01': 1}, unit='kg')
    legacy = json.dumps({'exported': '2026-05-01T10:00:00Z', 'unit': 'lb',
                         'history': [ent(1781000000000, '2026-06-09'), ent(1780000000000, '2026-05-28', 'core'), None, {'d': '2026-05-01'}],
                         'restDays': {'2026-05-30': 1}, 'customWorkouts': {}, 'customExercises': {}})
    msg = restore(pg, legacy)
    s = state(pg)
    ts = sorted(e['ts'] for e in s['hist'])
    res('older history format: merged, duplicates and broken entries skipped', ts == [1780000000000, 1781000000000], f'ts={ts} msg={msg!r}')
    res('older history format: rest days merged and unit taken', s['rd'] == {'2026-06-01': 1, '2026-05-30': 1} and s['unit'] == 'lb', f"rd={s['rd']} unit={s['unit']}")
    for h in ('menu', 'cal', 'prog', 'hist'):
        pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(200)
    res('older history format: pages render after restore', not pg.errs, pg.errs)
    b.close()

    # 4. stored state from an older release missing newer fields still loads with defaults
    b, pg = page(p)
    pg.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('wm-state'));
      const keep={dv:s.dv,onb:s.onb,hist:[{ts:1781000000000,d:'2026-06-09',s:'full',w:{},done:{},eff:1}]};
      localStorage.setItem('wm-state',JSON.stringify(keep))}""")
    pg.reload(); pg.wait_for_timeout(300)
    pg.evaluate("location.hash='menu'"); pg.wait_for_timeout(250)
    s = state(pg)
    missing = [k for k in ('unit', 'last', 'lastm', 'wm', 'rxo', 'cw', 'cex', 'rd', 'gone', 'lastsets', 'rest', 'warm', 'level', 'simple', 'plan', 'sov', 'lvl') if s.get(k) is None]
    res('old stored state: missing fields get defaults', not missing and len(s['hist']) == 1, f'missing={missing}')
    for h in ('menu', 'cal', 'prog', 'hist', 'account', 'body'):
        pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(200)
    res('old stored state: every main page renders without errors', not pg.errs, pg.errs)
    b.close()

    # 5. a format-1 backup whose state has no dv restores and survives the next start (the data-version check used to wipe it)
    b, pg = page(p)
    nodv = json.dumps({'app': 'workout-menu', 'format': 1, 'version': '1.0.0', 'exported': '2026-06-10T10:00:00Z',
                       'state': {'onb': 1, 'unit': 'kg', 'hist': [ent(1781000000000, '2026-06-09'), ent(1781086400000, '2026-06-10')]}})
    restore(pg, nodv); pg.reload(); pg.wait_for_timeout(400)
    s = state(pg)
    res('backup without dv: workouts survive the restart after restore', len(s['hist']) == 2 and s.get('dv') == 3, f"hist={len(s['hist'])} dv={s.get('dv')}")
    # 6. a backup marked with an older data version (a test build before 1.0) is refused with a message, nothing changes
    old = json.dumps({'app': 'workout-menu', 'format': 1, 'version': '0.9', 'state': {'dv': 2, 'hist': [ent(1781000000000, '2026-06-09')]}})
    msg = restore(pg, old)
    res('backup with an older dv: refused with a message', 'before 1.0.0' in msg and len(state(pg)['hist']) == 2, msg)
    res('backup dv cases: no script errors', not pg.errs, pg.errs)
    b.close()

print(f'cases {len(R)} fails {R.count(False)}')
