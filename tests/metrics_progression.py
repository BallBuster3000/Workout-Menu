import json,sys,collections
d=json.load(open(sys.argv[1])); verbose='-v' in sys.argv
tot=collections.Counter(); flags=collections.defaultdict(list)
for u,rows in d.items():
    if u.endswith('_errs') or not isinstance(rows,list): continue
    by=collections.defaultdict(list)
    for r in rows: by[(r['sid'],r['k'],r['gi'])].append(r)
    for key,rs in by.items():
        for i,r in enumerate(rs):
            tot['sessions']+=1
            if not r['met']: tot['missed']+=1
            if r['kind']=='own': tot['own']+=1
            if r['kind']=='est':
                tot['est']+=1
                if r['hard']>1.05: flags['est too heavy'].append((u,key,r['load'],r['hard']))
            if i==0: continue
            p=rs[i-1]
            if r['load']>p['load']*1.001:
                tot['up']+=1
                pct=r['load']/p['load']-1
                if pct>.15 and p['load']>=12: flags['increase >15% on a load of 12+'].append((u,key,p['load'],r['load'],round(pct*100)))
                if not p['met']: flags['up after miss'].append((u,key,p['load'],r['load']))
            elif r['load']<p['load']*.999:
                tot['down']+=1
                if p['met'] and 'Easy week' not in r['why'] and 'weeks since' not in r['why'] and 'days off' not in r['why']: flags['down after success'].append((u,key,p['load'],r['load'],r['why'][:50]))
                else: tot['down_after_miss']+=1
            else:
                tot['same']+=1
        # stall: met every session, nothing changed in load or target for 5 in a row
        run=0
        for i in range(1,len(rs)):
            same=rs[i]['load']==rs[i-1]['load'] and rs[i]['target']==rs[i-1]['target'] and rs[i-1]['met']
            run=run+1 if same else 0
            if run>=4: flags['stalled 5+ sessions while meeting target'].append((u,key)); break
        # hardness: sessions where the load is too heavy to hit target (hard>1.0)
        for r in rs:
            if r['hard']>1.08: tot['too_heavy_sessions']+=1
print({k:v for k,v in tot.items()})
print('miss rate %.0f%%'%(100*tot['missed']/tot['sessions']), ' up %.0f%% same %.0f%% down %.0f%% of transitions'%tuple(100*tot[k]/max(1,tot['up']+tot['same']+tot['down']) for k in('up','same','down')))
for f,v in flags.items():
    print('\n##',f,len(v))
    for x in v[:(40 if verbose else 8)]: print('  ',x)
