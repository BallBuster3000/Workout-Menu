"""Onboarding flow and main pages in WebKit (Safari's engine) and Chromium. Run by hand:
python3 -m playwright install webkit, serve the repo on 8765, then python3 webkit_smoke.py from tests/.
Prints PASS/FAIL per engine and 'cases N fails M'."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import skip_wc
import re
from playwright.sync_api import sync_playwright
U = 'http://localhost:8765/index.html'
R = []
def res(name, ok, detail=''):
    R.append(ok); print(('PASS ' if ok else 'FAIL ') + name, '|', str(detail)[:200], flush=True)
BTN = """()=>{const p=document.querySelector('#ov:not([hidden]) .panel');if(!p)return null;const vh=innerHeight,bad=[];
  [...p.querySelectorAll('.sheetb .btn,.onbn .btn,.confirm .btn')].forEach(b=>{const r=b.getBoundingClientRect();if(r.width&&(r.top<-0.5||r.bottom>vh+0.5))bad.push(b.textContent.trim())});return bad}"""
with sync_playwright() as p:
    for name in ('chromium', 'webkit'):
        try: br = getattr(p, name).launch()
        except Exception as e: print('SKIP', name, 'cannot launch:', str(e)[:200]); continue
        for (w, h) in [(320, 568), (390, 844), (844, 390)]:
            pg = br.new_context(viewport={'width': w, 'height': h}).new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
            pg.goto(U + '#account'); pg.evaluate('localStorage.clear()'); pg.goto(U + '#account'); pg.wait_for_timeout(700); skip_wc(pg)
            t = pg.inner_text('#ov .panel') if pg.locator('#ov:not([hidden]) .panel').count() else ''
            res(f'{name} {w}x{h}: question 1 opens full screen on a deep link, with no Skip or close', 'Question 1 of 10' in t and pg.locator('#ov .panel [data-onbskip], #ov .panel [data-close]').count() == 0, t[:60])
            for i in range(9):
                bad = pg.evaluate(BTN)
                if bad: res(f'{name} {w}x{h}: question {i+1} buttons reachable', False, bad)
                if pg.locator('#ov .panel [data-oa]').count(): pg.click('#ov .panel [data-oa]')
                pg.wait_for_timeout(80); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(200)
            res(f'{name} {w}x{h}: About you step buttons reachable', not pg.evaluate(BTN), '')
            pg.fill('#oname', 'Sam'); pg.click('#ov .panel [data-ob="1"]'); pg.wait_for_timeout(500)
            for h2 in ['account', 'menu', 'cal', 'prog', 'lib', 'history', 'body', 'howrec', 'privacy', 's-full']:
                pg.evaluate(f"location.hash='{h2}'"); pg.wait_for_timeout(200)
                tx = pg.inner_text('#app')
                res(f'{name} {w}x{h}: page {h2} renders', len(tx) > 20 and not re.search(r'\bundefined\b|\bNaN\b|\[object', tx), tx[:50])
            pg.evaluate("location.hash='account'"); pg.wait_for_timeout(200)
            res(f'{name} {w}x{h}: name shown in Account header', pg.locator('.r.prof .t').first.inner_text() == 'Sam', '')
            res(f'{name} {w}x{h}: no page errors', not errs, errs)
        br.close()
print('cases', len(R), 'fails', R.count(False))
