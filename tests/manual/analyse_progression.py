import json,sys,collections
d=json.load(open(sys.argv[1])); only=sys.argv[2:] 
for u,rows in d.items():
    if u.endswith('_errs') or not isinstance(rows,list): continue
    if only and u not in only: continue
    by=collections.defaultdict(list)
    for r in rows: by[(r['sid'],r['k'],r['gi'])].append(r)
    print('==',u)
    for (sid,k,gi),rs in by.items():
        print(f"{sid:12}{k:10}{gi[:10]:10}", ' '.join(f"{r['load']:g}x{r['target']}{'' if r['met'] else '!'}" for r in rs), '|', ' '.join(r['kind'][:2] for r in rs))
