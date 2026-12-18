"""Progression simulation: 4 lifters x every workout x several sessions.
Each lifter has a hidden strength per exercise (an Epley 1RM that grows a little each session). Each session the app's
displayed suggestion is read through the real functions (rxOf, nextFor), the lifter performs it (completing the reps
the hidden strength allows) and the result is logged the way finishActive does. We then judge whether the weight went up,
held or went down sensibly.
usage (server on 8765): python3 sim_progression.py out.json [sessions] [workout-id ...]
"""
import sys, json, datetime, re
from playwright.sync_api import sync_playwright

U = 'http://localhost:8765/_sim.html'
OUT = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8
ONLY = sys.argv[3:]

LIFTERS = {
    # strength = total kg for 10 reps on a bench-like lift (REL 1.0); growth per session; miss = chance of a bad day
    'novice_f': dict(goal='health', S=24, grow=.012, miss=.10, sex='f'),
    'inter_m':  dict(goal='muscle', S=80, grow=.006, miss=.08, sex='m'),
    'older':    dict(goal='health', S=22, grow=.004, miss=.15, sex='f'),
    'advanced': dict(goal='muscle', S=120, grow=.003, miss=.05, sex='m'),
}

JS = r"""
({u, N, only}) => {
  const out = [];
  const ids = Object.keys(S).filter(id => !String(id).startsWith('cd-') && (!only.length || only.includes(id)));
  const rnd = (() => { let s = u.seed; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296 })();
  const cap = {}; // hidden 1RM in total kg per exercise
  const capOf = k => { if (!(k in cap)) { const rel = REL[k] != null ? REL[k] : .4; cap[k] = u.S * rel * (1 + 10 / 30) * (.9 + .2 * rnd()) } return cap[k] };
  const repsMax = (k, tot) => 30 * (capOf(k) / tot - 1);
  for (const sid of ids) {
    state.hist = []; state.last = {}; state.lastm = {}; state.lastsets = {}; state.rxo = {}; state.pend = {}; PGC = null; PGM = null; PGB = null;
    for (const k in cap) delete cap[k];
    const day0 = new Date(2026, 0, 5, 18);
    for (let n = 0; n < N; n++) {
      const dt = new Date(day0.getTime() + n * 3.5 * 864e5); dt.setHours(18);
      window.__setNow(dt.getTime());
      PGC = null; PGM = null; PGB = null; PGM = null;
      curSid = sid; location.hash = '#s-' + sid;
      const L = curLv(sid), its = itemsOf(sid, L), rows = [], sets = {}, w = {};
      const walk = (list, ssh, gi) => { for (const x of list) { if (x.ss) { walk(x.items, x.ss, x.ss); continue }
        const k = x[0]; if (!exInfo(k) || !x[3]) continue;
        const rx = rxOf(sid, k, x[2], ssh), p = pgParse(rx); if (!p || !(p.n > 0)) continue;
        const cnt = setsOf(rx, ssh), nx = nextFor(k, x[2], ssh), step = toKg(wStep(k)) || 1, mode = wmOf(k);
        let load = nx && nx.w > 0 ? nx.w : null, kind = nx ? nx.kind : 'none';
        const tot = v => conv(v, mode, 'total');
        if (load == null) { // lifter picks a first load: ~10 reps worth, rounded to the step
          const t10 = capOf(k) / (1 + 10 / 30) * .92; load = Math.max(step, Math.round(conv(t10, 'total', mode) / step) * step); kind = 'own' }
        const grow = 1 + u.grow * n, bad = rnd() < u.miss ? .93 : 1;
        const eff = capOf(k) * grow * bad;
        const sl = [], lg = [];
        for (let i = 0; i < cnt; i++) { const rm = 30 * (eff / tot(load) - 1) - i * .5; const done = Math.max(0, Math.min(p.n, Math.floor(rm + 1e-9))); lg.push([done, load]); sl.push(done) }
        const met = sl.every(r => r >= p.n);
        rows.push({ step, sid, n, k, gi: ssh || '', rx, target: p.n, sets: cnt, load, kind, why: nx ? nx.why : '', done: sl, met,
                    hard: +(tot(load) / (eff / (1 + p.n / 30))).toFixed(2), lastW: nx && nx.last ? nx.last.w : null });
        sets[k] = lg; w[k] = load; } };
      walk(its, null);
      out.push(...rows);
      // log
      const e = { ts: dt.getTime(), d: ymd(dt), s: sid, w, sets, dur: 2400 }; if (pgDeloadNow()) e.dl = 1; const wm = {}; for (const k in w) if (wmOf(k) === 'each') wm[k] = 'each'; if (Object.keys(wm).length) e.wm = wm;
      state.hist.push(e); Object.assign(state.last, w); for (const k in w) state.lastm[k] = wmOf(k); persist();
    }
  }
  return out;
}
"""

NAMES = 'S state REL PGC PGM PGB curSid active exInfo curLv itemsOf rxOf nextFor pgParse setsOf wStep toKg wmOf conv ymd persist ldOf pgFor ctxHold pgDeloadNow progRx canLv dswToday progOn'.split()
def make_copy():
    # a scratch copy next to index.html, so its relative paths work, with the app's names put on window
    html = open('../app/index.html').read()
    hook = ''.join("try{Object.defineProperty(window,'%s',{get:()=>%s,set:v=>{%s=v},configurable:true})}catch(e){}\n" % (n, n, n) for n in NAMES)
    html = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', html)  # the scratch copy adds an inline script, which the app's policy would block
    open('../app/_sim.html', 'w').write(html.replace('</body>', '<script>' + hook + '</script>\n</body>'))

def run():
    make_copy()
    res = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--no-sandbox'])
        for name, u in LIFTERS.items():
            ctx = b.new_context(viewport={'width': 390, 'height': 844})
            pg = ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            pg.add_init_script("""(()=>{let off=0,real=Date,fixed=null;window.__setNow=t=>{fixed=t};
              class D extends real{constructor(...a){if(a.length)super(...a);else super(fixed!=null?fixed:real.now())}static now(){return fixed!=null?fixed:real.now()}}
              window.Date=D})()""")
            pg.goto(U)
            pg.evaluate("s=>localStorage.setItem('wm-state',JSON.stringify(s))", {'dv': 3, 'onb': 1, 'unit': 'kg', 'goal': {'main': u['goal']}, 'sex': u['sex']})
            pg.goto(U); pg.wait_for_timeout(600)
            u = dict(u, seed=len(name) * 7919 + 13)
            try:
                res[name] = pg.evaluate(JS, {'u': u, 'N': N, 'only': ONLY})
            except Exception as ex:
                res[name] = {'error': str(ex)[:600]}
            res[name + '_errs'] = errs[:5]
            ctx.close()
        b.close()
    json.dump(res, open(OUT, 'w'))
    for k, v in res.items():
        print(k, len(v) if isinstance(v, list) else v)

run()
