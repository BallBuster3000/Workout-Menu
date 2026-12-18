import json,sys,collections
import os; os.makedirs('out', exist_ok=True)
d=json.load(open(sys.argv[1]));days=d['days']
print('persona',d['persona'],'findings',len(d['findings']))
for f in d['findings'][:12]:print('  F',f)
done=[x for r in days for x in r.get('done',[])]
print('sessions',len(done),'days trained',sum(1 for r in days if r.get('done')))
print('top workouts',collections.Counter(done).most_common(12))
heroes=collections.Counter(r.get('hero') for r in days);print('heroes',heroes.most_common(10))
lv=collections.Counter();
for r in days:
    s=r.get('seen') or {}
    for p in s.get('picks',[])[:1]: lv[p[2]]+=1
print('top pick difficulty',lv)
w=[r['seen']['words'] for r in days if r.get('seen')];print('home words min/avg/max',min(w),sum(w)//len(w),max(w))
rk=[r['seen']['ranks'] for r in days if r.get('seen')];mn=[r['seen']['menus'] for r in days if r.get('seen')]
print('rank badges first day seen',next((r['day'] for r in days if r.get('seen',{}).get('ranks',0)>1),None),'menus first',next((r['day'] for r in days if r.get('seen',{}).get('menus',0)>0),None))
print('rest-day heroes',sum(1 for r in days if r.get('rest')),'checkins',sum(1 for r in days if r.get('checkin_shown')),'weighed',sum(1 for r in days if r.get('weighed')))
print('perf last',d['perf'][-1] if d['perf'] else None,'storage',d['storage'][-1] if d['storage'] else None)
if d['persona']=='antoine':
    fe=[f for r in days for f in r.get('feel',[])]
    print('followed top',sum(1 for f in fe if f['pick']==f['top']),'/',len(fe),'cardio wanted',sum(f['cardio_wanted'] for f in fe),'cardio offered when wanted',sum(1 for f in fe if f['cardio_wanted'] and f['cardio_offered']))
    # consecutive full body
    prev=[];cc=0
    for r in days:
        if any('full' in x for x in r.get('done',[])) and any('full' in x for x in prev):cc+=1
        prev=r.get('done',[]) or prev if r.get('done') else []
    print('full body two days running',cc)
    hp=collections.Counter(p[1] for r in days for p in (r.get('seen') or {}).get('picks',[])[:1]);print('top picks',hp.most_common(15))
print('final',{k:v for k,v in d.get('final',{}).items() if k!='prog'})
