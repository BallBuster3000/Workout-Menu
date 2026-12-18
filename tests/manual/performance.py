import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))); from onb import finish_onb
from playwright.sync_api import sync_playwright
import os; os.makedirs('out', exist_ok=True)
U='http://localhost:8765/index.html'
import sys
U=sys.argv[1] if len(sys.argv)>1 else U
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844});pg.on('pageerror',lambda e:print('ERR',e))
    pg.goto(U);pg.evaluate('localStorage.clear()');pg.reload();pg.wait_for_timeout(300);finish_onb(pg)
    pg.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('wm-state'));s.tips={start:1,edit:1,live:1,week:1,sg:1,hist:1};s.goal={main:'muscle',second:'move'};s.showAll=true;
    const ids=['full','swim','db-lower','core','mobility','upper-bench','lower-squat','intervals','func'];s.hist=[];s.soreDays={};
    for(let n=1;n<1100;n++){const x=new Date();x.setDate(x.getDate()-Math.floor(n*0.9));const d=x.toISOString().slice(0,10);s.hist.push({ts:x.getTime()-n*1000,d,s:ids[n%9],dur:2400,eff:n%3+1,w:{squat:60+n%20,goblet:20+n%8,bench:50+n%15,dbrdl:16},ws:{}});if(n%17==0)s.soreDays[d]={a:{knee:1},u:1}}
    localStorage.setItem('wm-state',JSON.stringify(s))}""")
    pg.reload();pg.wait_for_timeout(800)
    for h in ['menu','prog','history','cal','lib','recs','howrec','s-full','sore','account','menu']:
        t=pg.evaluate(f"""()=>new Promise(r=>{{const t0=performance.now();location.hash='{h}';requestAnimationFrame(()=>r(performance.now()-t0))}})""")
        pg.wait_for_timeout(250);print(f'{h:8} {t:6.1f} ms')
    t=pg.evaluate("()=>{const t0=performance.now();for(let i=0;i<5;i++)dispatchEvent(new HashChangeEvent('hashchange'));return (performance.now()-t0)/5}");print('rerender menu avg',round(t,1))
    cdp=pg.context.new_cdp_session(pg);cdp.send('Profiler.enable');cdp.send('Profiler.setSamplingInterval',{'interval':100});cdp.send('Profiler.start')
    for i in range(10):
        pg.evaluate("location.hash='menu'");pg.wait_for_timeout(30);pg.evaluate("location.hash='prog'");pg.wait_for_timeout(30)
    prof=cdp.send('Profiler.stop')['profile']
    import collections
    self=collections.Counter();byid={n['id']:n for n in prof['nodes']}
    for s in prof['samples']:
        n=byid[s];cf=n['callFrame'];self[(cf['functionName'] or 'anon')+':'+str(cf['lineNumber'])+':'+str(cf['columnNumber'])]+=1
    print(self.most_common(15))
