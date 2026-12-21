"""Try to break the app (run by hand for larger changes; needs the server on 8765, or pass a port).
A seeded monkey taps random controls on every page and sheet, types hostile values into every field,
spams navigation and double taps, starts and abandons workouts. Separate passes feed it corrupted
storage, go offline, change the time zone and the clock, and resize the screen mid-use.
After every step it checks: script errors, leaked NaN / undefined / null / Infinity / [object Object]
text, and sideways overflow. Prints one line per problem and 'cases N fails M'.
Usage: python3 hammer.py [port] [steps] [seed]"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_real, finish_onb
import json, random, re, sys, datetime
from playwright.sync_api import sync_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else '8765'
STEPS = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
U = f'http://localhost:{PORT}/index.html'
os = _os; os.makedirs('out/hammer', exist_ok=True)
R, seen = [], set()
def res(name, ok, detail=''):
    R.append(dict(case=name, ok=bool(ok), detail=str(detail)[:400]))
    if not ok: print('FAIL', name, '|', str(detail)[:400], flush=True)

LEAK = re.compile(r'\bNaN\b|\bundefined\b|\bInfinity\b|\[object Object\]|(?<![\w-])null(?![\w-])')
HOSTILE = ['', ' ', '0', '-1', '-0', '1e309', '99999999999', '3.14159265358979', '1,5', '٣', 'NaN', 'Infinity',
           '<img src=x onerror=window.__xss=1>', '"><script>window.__xss=1</script>', "'; DROP TABLE x;--",
           '🏋️‍♀️💪🏽', 'Ω' * 300, 'a' * 5000, '‮evil', '   spaced   ', '12abc', '0x1F', '.5', '5.', '٠٫٥']
PAGES = ['menu', 'prog', 'lib', 'cal', 'account', 'help', 'prefs', 'data', 'settings', 'body', 'analysis', 'sore', 'hist', 'build']
CHECK = """()=>{const ov=document.querySelector('#ov:not([hidden]) .panel');const roots=[document.getElementById('app'),ov].filter(Boolean);
 const t=roots.map(r=>r.innerText).join('\\n');const W=innerWidth;
 const wide=[...document.querySelectorAll('#app *, #ov .panel *')].filter(e=>{const r=e.getBoundingClientRect();if(!r.width||r.right<=W+1)return false;
   for(let p=e.parentElement;p;p=p.parentElement){const s=getComputedStyle(p);if(/auto|scroll|hidden/.test(s.overflowX))return false}return true}).slice(0,3).map(e=>e.tagName+'.'+e.className);
 return {t, wide, xss: !!window.__xss, hash: location.hash, sheet: !!ov}}"""

def check(pg, where):
    c = pg.evaluate(CHECK)
    m = LEAK.search(c['t'])
    for name, bad, det in (('leaked value in text', m, m and c['t'][max(0, m.start() - 50):m.end() + 30]),
                           ('content wider than the screen', c['wide'], c['wide']),
                           ('typed text ran as code', c['xss'], ''),
                           ('script error', pg.errs, pg.errs[:2])):
        key = (name, where.split(' ')[0], str(det)[:60])
        if bad and key not in seen:
            seen.add(key); res(f'{name} ({where})', False, det)
    pg.errs.clear()

def new(p, w=390, h=844, tz='Europe/London', pre=None, real=True):
    b = p.chromium.launch(args=['--no-sandbox']); ctx = b.new_context(viewport={'width': w, 'height': h}, timezone_id=tz)
    pg = ctx.new_page(); pg.errs = []
    pg.on('pageerror', lambda e: pg.errs.append((str(e) + ' @ ' + ' < '.join(l.strip() for l in (e.stack or '').split('\n')[1:4]))[:300]))
    pg.on('dialog', lambda d: d.dismiss())
    pg.goto(U); pg.evaluate('localStorage.clear()')
    if pre is not None: pg.evaluate("s=>localStorage.setItem('wm-state',s)", pre)
    pg.goto(U); pg.wait_for_timeout(500)
    if pre is None: (finish_real if real else finish_onb)(pg)
    pg.wait_for_timeout(200); return b, pg

def monkey(pg, rnd, steps, tag):
    for i in range(steps):
        a = rnd.random()
        try:
            if a < .08:
                pg.evaluate("h=>location.hash=h", rnd.choice(PAGES + ['s-' + rnd.choice(pg.evaluate('Object.keys(S)'))])); pg.wait_for_timeout(60)
            elif a < .11:
                pg.go_back(timeout=2000) if rnd.random() < .7 else pg.go_forward(timeout=2000); pg.wait_for_timeout(60)
                # Back from the first page leaves the app, as on a phone: come back rather than test the empty page
                if not pg.url.startswith(U): pg.go_forward(timeout=2000); pg.wait_for_timeout(60)
            elif a < .22:
                ins = pg.locator('#app input:visible, #ov .panel input:visible, #ov .panel textarea:visible, #app textarea:visible')
                n = ins.count()
                if n:
                    el = ins.nth(rnd.randrange(n)); typ = el.get_attribute('type') or 'text'
                    if typ in ('date', 'time', 'file', 'checkbox', 'radio', 'range'): continue
                    el.fill(rnd.choice(HOSTILE), timeout=1500); el.dispatch_event('change')
                    if rnd.random() < .5: el.press('Enter', timeout=1500)
            elif a < .25:
                pg.keyboard.press(rnd.choice(['Escape', 'Tab', 'Enter', 'Space', 'ArrowDown', 'Backspace']))
            else:
                btn = pg.locator('#ov:not([hidden]) .panel button:visible, #ov:not([hidden]) .panel a:visible, .confirm button:visible' if pg.locator('#ov:not([hidden]) .panel, .confirm').count() and rnd.random() < .8
                                 else '#app button:visible, #app a[href]:visible, .top button:visible, nav button:visible, nav a:visible, #toast button:visible, .tm button:visible')
                n = btn.count()
                if not n: pg.keyboard.press('Escape'); continue
                el = btn.nth(rnd.randrange(n)); txt = (el.inner_text(timeout=1000) or '').strip()
                # never wipe the run's own data on purpose, never leave the app
                if re.search(r'Delete all|Delete account|Sign out', txt) or (el.get_attribute('target') == '_blank'): continue
                el.click(timeout=1500, no_wait_after=True)
                if rnd.random() < .12: el.click(timeout=800, no_wait_after=True, force=True)  # double tap
            pg.wait_for_timeout(rnd.choice([0, 20, 60, 120]))
        except Exception as e:
            if 'Timeout' not in str(e) and 'detached' not in str(e) and 'not attached' not in str(e) and 'outside of the viewport' not in str(e) and 'intercepts pointer' not in str(e) and 'not visible' not in str(e):
                res(f'{tag}: the test could not act on the page', False, str(e)[:200])
        if i % 15 == 0: check(pg, f'{tag} step {i} {pg.evaluate("location.hash")}')
    check(pg, f'{tag} end')

try:
  with sync_playwright() as p:
      # 1. the monkey on a phone, a small phone with the largest text, and a tablet
      for k, (w, h, fs) in enumerate(((390, 844, '0'), (320, 640, '2'), (820, 1180, '0'))):
          b, pg = new(p, w, h)
          pg.evaluate(f"document.documentElement.dataset.fs='{fs}'")
          if k == 0:
              pg.goto(U + '#data'); pg.wait_for_timeout(300)
              if pg.locator('[data-seedyes]').count(): pg.click('[data-seedyes]'); pg.wait_for_timeout(500)
          monkey(pg, random.Random(SEED + k), STEPS // 3, f'monkey {w}x{h} text {fs}')
          st = pg.evaluate("localStorage.getItem('wm-state')")
          try: json.loads(st); ok = True
          except Exception: ok = False
          res(f'monkey {w}x{h}: saved data is still valid JSON', ok, (st or '')[:120])
          pg.reload(); pg.wait_for_timeout(600); check(pg, f'monkey {w}x{h} after reload')
          res(f'monkey {w}x{h}: the app still opens after the run', pg.locator('#app h1').count() >= 1 or pg.locator('#ov:not([hidden]) .panel').count() == 1, pg.evaluate('location.hash'))
          pg.screenshot(path=f'out/hammer/monkey_{w}.png'); b.close()

      # 2. corrupted and odd stored data: the app must open, not crash, and not lose the rest
      BAD = {'not JSON': '{oops', 'a number': '42', 'null': 'null', 'an array': '[]', 'empty object': '{}',
             'hist not a list': '{"onb":1,"dv":3,"hist":"x"}', 'hist with junk rows': '{"onb":1,"dv":3,"hist":[null,1,{"ts":"x"},{"ts":1,"d":"2026-13-45","s":"nope"}]}',
             'future data version': '{"onb":1,"dv":999,"hist":[]}', 'huge weights': '{"onb":1,"dv":3,"hist":[{"ts":1781000000000,"d":"2026-06-09","s":"full","w":{"squat":1e308},"done":{}}]}',
             'unknown session ids': '{"onb":1,"dv":3,"plan":["gone1","gone2"],"hist":[]}', 'negative rest': '{"onb":1,"dv":3,"rest":-50,"warm":-5,"hist":[]}',
             'strings for numbers': '{"onb":1,"dv":3,"rest":"abc","warm":"x","unit":"stone","hist":[]}'}
      for name, raw in BAD.items():
          b, pg = new(p, pre=raw)
          for r in ('menu', 'prog', 'cal', 'account', 'data'):
              pg.evaluate("h=>location.hash=h", r); pg.wait_for_timeout(150); check(pg, f'stored data: {name} on {r}')
          res(f'stored data: {name}: the app opens a page', pg.locator('#app h1').count() >= 1 or pg.locator('#ov:not([hidden]) .panel').count() == 1, pg.inner_text('body')[:80])
          b.close()

      # 3. offline mid-use, time zone far east, clock jumping back and to a leap day
      b, pg = new(p, tz='Pacific/Kiritimati')
      pg.context.set_offline(True)
      for r in PAGES: pg.evaluate("h=>location.hash=h", r); pg.wait_for_timeout(80)
      check(pg, 'offline, every page'); pg.context.set_offline(False)
      for t in ('2028-02-29T23:59:30', '2026-03-29T01:30:00', '2026-10-25T01:30:00', '2001-01-01T00:00:00', '2099-12-31T23:59:59'):
          pg.clock.set_system_time(datetime.datetime.fromisoformat(t)); pg.reload(); pg.wait_for_timeout(400)
          for r in ('menu', 'cal', 'prog'): pg.evaluate("h=>location.hash=h", r); pg.wait_for_timeout(120); check(pg, f'clock {t} on {r}')
      b.close()

      # 4. a workout: start, rotate the phone, start a different one, abandon with the back button, reload
      b, pg = new(p)
      sid = pg.evaluate("Object.keys(S).find(k=>S[k].g==='full')")
      pg.evaluate("h=>location.hash=h", 's-' + sid); pg.wait_for_timeout(300)
      if pg.locator('#start').count(): pg.click('#start'); pg.wait_for_timeout(300)
      for vw in ((844, 390), (320, 568), (390, 844)): pg.set_viewport_size({'width': vw[0], 'height': vw[1]}); pg.wait_for_timeout(150); check(pg, f'workout resized {vw}')
      for _ in range(5):
          pg.go_back(); pg.wait_for_timeout(80)
          if not pg.url.startswith(U): pg.goto(U); pg.wait_for_timeout(300); break   # backed out of the app: come back, as a person would
      pg.reload(); pg.wait_for_timeout(500); check(pg, 'workout after back spam and reload')
      res('workout: still in progress after leaving and reloading', pg.evaluate("!!(JSON.parse(localStorage.getItem('wm-active')||'null')||{}).sid"), '')
      b.close()

finally:
  json.dump(R, open('out/hammer.json', 'w'), indent=1)
  print('cases', len(R), 'fails', sum(not r['ok'] for r in R))
