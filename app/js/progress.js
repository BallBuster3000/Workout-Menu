/* Workout Menu: Sample history, progression glue, per-set weights and the Progress page. */
/* ---------- sample history: about three months, fixed dates so every device agrees ---------- */
const mulberry=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const BASE={squat:80,fsquat:60,rdl:70,deadlift:100,hipthrust:90,row:60,bench:70,landmine:40,cgpulldown:55,pulldown:55,facepull:25,sled:60,goblet:26,dbrdl:24,bulgarian:20,dblunge:18,stepup:16,slrdl:18,calf:24,dbbench:28,incline:24,floorpress:28,sarow:30,csrow:24,ohpseat:20,ohpstand:20,revfly:10,latraise:8,curl:14,hammer:14,inclcurl:12,skull:12,ohtri:20,kickback:8,swingkb:24,slam:8,rotthrow:6,carry:28,suitcase:26,halo:10,twist:8,thruster:14,renegade:14,lungepress:14};
const NOTES=['Left knee a little tight on squats','Felt strong, added a little weight','Short on time, skipped the last superset','Played soccer last night, legs heavy','Slept badly, kept it easy','Best session in weeks','Shoulder a bit sore, lighter on pressing'];
function seedHistory(){const real=new Set(Object.keys(state.last)),rnd=mulberry(20260903),have=new Set(state.hist.map(e=>e.d)),out=[],rdo={},N=91,inR=(d,a,b)=>d>=a&&d<=b;let lo=0,up=0;
 for(let i=0;i<N;i++){const d=new Date(2026,8,3+i),ds=ymd(d),dw=d.getDay();if(have.has(ds))continue;
  const beach=inR(ds,'2026-10-12','2026-10-20'),hotel=inR(ds,'2026-11-04','2026-11-07'),busy=inR(ds,'2026-09-21','2026-09-27')||inR(ds,'2026-11-16','2026-11-20'),trip=beach||hotel,r=rnd();let kinds;
  if(dw===1)kinds=['lower'];else if(dw===2)kinds=['upper'];else if(dw===3)kinds=[r<.55?'core':r<.85?'easy':'rest'];else if(dw===4)kinds=[r<.14?'rest':r<.55?'full':'lower'];else if(dw===5)kinds=[r<.1?'rest':'upper'];
  else if(dw===6){kinds=[r<.5?'intervals':r<.8?'functional':'easy'];if(rnd()<.2)kinds.push('mobility')}else kinds=[r<.62?'rest':r<.82?'mobility':'easy'];
  if(kinds[0]!=='rest'&&rnd()<(busy?.38:trip?.12:.1))kinds=['rest'];
  if(kinds[0]==='rest'){if(rnd()<.75)rdo[ds]='s';continue}
  const hr=rnd()<.55?6+Math.floor(rnd()*3):17+Math.floor(rnd()*3),mn=Math.floor(rnd()*50);
  kinds.forEach((k,j)=>{let id;
   if(k==='lower'){const x=ROT.lower[lo++%3];id=beach?'bw-lower':hotel?'db-lower':x}
   else if(k==='upper'){const x=ROT.upper[up++%3];id=beach?'bw-upper':hotel?'db-upper':x}
   else if(k==='full')id=beach?'bw-full':hotel?'db-full':'full';
   else if(k==='core')id=beach?'bw-cond':'core';
   else if(k==='intervals')id=beach?'bw-cond':hotel?'easy':'intervals';
   else if(k==='functional')id=trip?'easy':'functional';
   else id=k;
   const s=S[id],w={},wm={};
   if(s)for(const it of s.items)for(const x of(it.ss?it.items:[it])){const k2=x[0];if(!x[3]||rnd()<.08)continue;const kind=ldOf(k2);let v=(BASE[k2]||20)*(.9+.12*i/N)*(1+(rnd()-.5)*.05);if(trip&&(kind==='pair'||kind==='one'))v=Math.min(v,24);const step=(kind==='bar'||kind==='stack')?2.5:(v>=10?2:1);v=Math.max(step,Math.round(v/step)*step);w[k2]=v;if(kind==='pair')wm[k2]='each'}
   const e={ts:new Date(2026,8,3+i,hr+j,mn).getTime(),d:ds,s:id,cd:s.g==='mobility'?null:rnd()<.75,w,sample:1};
   if(Object.keys(wm).length)e.wm=wm;
   const note=ds==='2026-10-12'?'Beach trip: bodyweight only, no gym for 9 days':ds==='2026-11-04'?'Work trip: hotel gym, dumbbells only up to 24 kg':rnd()<.07?NOTES[Math.floor(rnd()*NOTES.length)]:'';if(note&&j===0)e.note=note;
   out.push(e)})}
 const seen=new Set(state.hist.map(e=>e.ts));state.hist=state.hist.concat(out.filter(e=>!seen.has(e.ts)));state.rd=Object.assign(rdo,state.rd);
 for(const e of out)for(const k in e.w)if(!real.has(k)){state.last[k]=e.w[k];state.lastm[k]=(e.wm&&e.wm[k])||'total'}
 state.seeded=1;persist()}
function clearSample(){state.gone=(state.gone||[]).concat(state.hist.filter(e=>e.sample).map(e=>e.ts));state.hist=state.hist.filter(e=>!e.sample);for(const k in state.rd)if(state.rd[k]==='s')delete state.rd[k];state.last={};state.lastm={};for(const e of[...state.hist].sort((a,b)=>a.ts-b.ts))for(const k in e.w||{}){state.last[k]=e.w[k];state.lastm[k]=(e.wm&&e.wm[k])||'total'}persist()}

/* picker */
let pick={q:'',a:'All',sel:[]};
function pkRows(){const ks=libFilter(pick.q,pick.a).sort((x,y)=>exName(x).localeCompare(exName(y)));
 const q=pick.q.trim(),nw=`<button class="r act pknew" type="button" data-pknew><span class="m"><span class="t">+ ${q?'Create “'+esc(q)+'”':'Create a new exercise'}</span>${ks.length?'':'<span class="s">Not in the library yet. Add it in a few seconds.</span>'}</span></button>`;
 return ks.length?ks.map(k=>`<button class="r pk" type="button" data-pk="${k}" aria-pressed="${pick.sel.includes(k)}"><span class="ck"></span><span class="m"><span class="t">${esc(exName(k))}</span><span class="s">${esc(exSub(k))}</span></span></button>`).join('')+nw:nw}
const pkBtn=()=>pick.sel.length?`Add ${pick.sel.length} exercise${pick.sel.length===1?'':'s'}`:'Select exercises';
function openPick(mode,at){pick={q:'',a:'All',sel:[],mode:mode||'draft',at};panel.innerHTML=`<div class="grab"></div><div class="ph"><h2 id="ovt">${pick.mode==='swap'||pick.mode==='dswap'?'Change exercise':'Add exercises'}</h2>${X}</div><div class="psearch"><input id="pq" type="search" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" placeholder="Search exercises" autocomplete="off" aria-label="Search exercises"><div class="chips" id="pc">${chipsH('data-pa',['All'].concat(AREAS),'All')}</div></div><div class="grp pgrp" id="pl">${pkRows()}</div>${pick.mode==='swap'||pick.mode==='dswap'?'':`<div class="sticky"><button class="btn" type="button" data-pkadd id="pkb">${pkBtn()}</button></div>`}`;showOv('tall')}

/* suggest */
let sug={areas:[],eq:'gym',n:6},nexRet=null;
function openSug(err){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Suggest exercises</h2><p class="prx">Pick what to train. You can change the list after.</p></div>${X}</div>
<p class="lbl">Body areas</p><div class="chips wrapc">${chipsH('data-sa',AREAS,sug.areas,1)}</div>
<p class="lbl">Main muscles (optional)</p><div class="chips wrapc">${Object.keys(MUSCLES).map(m=>`<button class="chip" type="button" data-nemu="${m}" aria-pressed="${(nex.m||[]).includes(m)}">${MUSCLES[m]}</button>`).join('')}</div> <p class="lbl">Equipment</p><span class="choice"><button type="button" data-se="gym" aria-pressed="${sug.eq==='gym'}">Gym</button><button type="button" data-se="db" aria-pressed="${sug.eq==='db'}">Dumbbells</button><button type="button" data-se="bw" aria-pressed="${sug.eq==='bw'}">None</button></span>
<p class="lbl">Length</p><span class="choice"><button type="button" data-sn="4" aria-pressed="${sug.n===4}">Short · 4</button><button type="button" data-sn="6" aria-pressed="${sug.n===6}">Normal · 6</button><button type="button" data-sn="8" aria-pressed="${sug.n===8}">Long · 8</button></span>
${err?`<p class="err">${esc(err)}</p>`:''}<div class="sheetb"><button class="btn" type="button" data-sugo>${draft&&draft.items.length?'Replace list with suggestions':'Suggest exercises'}</button></div>`;showOv()}
function suggest(){const pools=sug.areas.map(a=>Object.keys(META).filter(k=>META[k][1]===a&&eqOk(META[k][2],sug.eq)));
 const out=[],rnd=a=>a.splice(Math.floor(Math.random()*Math.min(a.length,3)),1)[0];
 let guard=0;while(out.length<sug.n&&pools.some(p=>p.length)&&guard++<50)for(const p of pools){if(out.length>=sug.n)break;let k;while(p.length&&(k=rnd(p))&&out.includes(k));if(k&&!out.includes(k))out.push(k)}
 return out}

/* rx editor */
let rxCtx=null;
const splitRx=rx=>{const m=String(rx).match(/^(\d+)\s*x\s*(.*)$/i);return m?{s:+m[1],a:m[2].trim()}:{s:null,a:String(rx)}};
function bump(str,d){if(!/\d/.test(str))return str.replace(/max/i,'').trim()?String(Math.max(1,10+d))+' '+str.replace(/max/i,'').trim():String(Math.max(1,10+d));const step=/min/.test(str)?1:/sec|m\b|m$/.test(str)?5:1;return str.replace(/(\d+)(?:\s*-\s*(\d+))?/,(all,a,b)=>{const na=Math.max(1,+a+d*step);return b?na+'-'+Math.max(na,+b+d*step):String(na)})}
function wSrc(){return active&&active.sid===curSid?active:pendObj(curSid)}
function wStep(k){const l=ldOf(k),big=l==='bar'||l==='stack';return state.unit==='kg'?(big?2.5:1):(big?5:2.5)}
/* next-session suggestion: double progression from the last two sessions */
const REL={bench:1,dbbench:1,incline:.85,decline:1,floorpress:.9,ohpseat:.65,ohpstand:.6,landmine:.5,latraise:.25,kbpushpress:.6,row:.9,kbrow:.9,sarow:.8,csrow:.9,pulldown:.9,cgpulldown:.9,facepull:.35,revfly:.2,curl:.4,hammer:.45,inclcurl:.35,skull:.35,kickback:.2,ohtri:.35,squat:1.3,fsquat:1.1,goblet:.6,bulgarian:.5,dblunge:.6,stepup:.5,lunge:.6,latlunge:.5,lungepress:.45,deadlift:1.6,rdl:1.2,dbrdl:1,slrdl:.5,hipthrust:1.4,swingkb:.6,kbclean:.5,kbhpull:.5,kbamswing:.5,thruster:.5,kbthruster:.45,kbcomplex:.5,calf:1,suitcase:.7,carry:.8,halo:.3,twist:.3};
/* An exercise done for the first time in a kind of workout: the weight is worked out from what you can lift, not copied.
   1. Your best recent set of this exercise in other kinds of workout gives an estimated one-rep max (Epley: weight x (1 + reps / 30)).
   2. That is turned into a weight for the reps this workout asks.
   3. It is scaled by how this kind of workout loads you, learned from other exercises you have done in both kinds (median ratio of what you lifted to what the one-rep max predicted); without enough data, circuit kinds (core, functional, conditioning) use 80% against strength kinds. */
const CTXP={core:.8,func:.8,cond:.75};
function ctxEst(k,rx0){const G=ctxG();if(!G)return null;const rx=rx0||exInfo(k)[3],p=pgParse(rx);if(!p||p.kind!=='reps'||!(p.n>0))return null;
 const ix=pgIndex(),from=addD(ymd(),-84),e1=(x,k2)=>{let b=0;for(const t of x.sets||[]){const r=t[0],w=conv(t[1]||0,x.mode,'total');if(w>0&&r>0&&r<=12)b=Math.max(b,w*(1+r/30))}return b};
 let best=null;for(const x of ix[k]||[]){if(x.g===G||x.nc||x.d<from)continue;const v=e1(x);if(v>0&&(!best||v>best.v))best={v,x}}
 if(!best)return null;
 const ratios=[];for(const j in ix){if(j===k)continue;const here=ix[j].filter(x=>x.g===G&&!x.nc),away=ix[j].filter(x=>x.g!==G&&!x.nc&&x.d>=from);if(!here.length||!away.length)continue;
  const o=Math.max(...away.map(x=>e1(x)));if(!(o>0))continue;const rs=[];for(const x of here)for(const t of x.sets||[]){const r=t[0],w=conv(t[1]||0,x.mode,'total');if(w>0&&r>0&&r<=20)rs.push(w/(o/(1+r/30)))}
  if(rs.length){rs.sort((a,b)=>a-b);ratios.push(rs[Math.floor(rs.length/2)])}}
 let f,src;if(ratios.length>=2){ratios.sort((a,b)=>a-b);f=ratios[Math.floor(ratios.length/2)];src='how you lift in '+(GN[G]||G)+' workouts'}else{f=(CTXP[G]||1)/(CTXP[best.x.g]||1);src=f===1?'':'the usual drop in '+(GN[G]||G)+' workouts'}
 f=Math.max(.4,Math.min(1.15,f));const st=toKg(wStep(k)),tot=best.v/(1+p.n/30)*f,v=Math.max(st,Math.round(conv(tot,'total',wmOf(k))/st)*st),bs=(best.x.sets||[]).reduce((a,t)=>(t[1]||0)>(a[1]||0)?t:a,[0,0]);
 return{last:null,w:v,ws:null,rx,kind:'est',why:'New in '+(GN[G]||G)+' workouts. Worked out from your best '+(GN[best.x.g]||best.x.g)+' set ('+show(conv(bs[1],best.x.mode,wmOf(k)))+' '+state.unit+' x '+bs[0]+'), for '+p.n+' reps'+(src?' and '+src:'')+'. Start here and adjust.'}}
function estFor(k,rx0){if(!REL[k]||!META[k])return null;const lt=META[k][2],st=toKg(wStep(k));let best=null;
 for(const e of sorted()){if(!e.w)continue;for(const src in e.w){if(src===k||!(e.w[src]>0)||!REL[src]||!META[src])continue;const same=META[src][2]===lt,pat=PAT[src]===PAT[k],sc=(same?2:0)+(pat?1:0);if(!same&&!(lt==='bar'||lt==='stack'||lt==='one'||lt==='pair'))continue;if(!best||sc>best.sc)best={src,e,sc}}if(best&&best.sc===3)break}
 if(!best||best.sc<2)return null;const tot=conv(best.e.w[best.src],entMode(best.e,best.src),'total')*REL[k]/REL[best.src],v=Math.max(st,Math.round(conv(tot,'total',wmOf(k))/st)*st);
 return{last:null,w:v,ws:null,rx:rx0||exInfo(k)[3],kind:'est',why:'New to you. Estimated from your '+exName(best.src)+' ('+show(conv(best.e.w[best.src],entMode(best.e,best.src),wmOf(best.src)))+' '+state.unit+'). Start here and adjust.'}}
/* A back-to-back set is done with one pair of dumbbells or one kettlebell, so its loaded exercises are judged together:
   - a weight goes up only when more than half of the loaded exercises in the set are ready to go up
   - an estimate for a new exercise never goes above the heaviest weight already used in that set */
const sharedLd=x=>ldOf(x)==='pair'||ldOf(x)==='one';
function grpPeers(k){if(!sharedLd(k)||!curSid||!S[curSid])return[];for(const g of itemsOf(curSid,curLv(curSid))){if(g.ss&&g.items.some(y=>y[0]===k))return g.items.filter(y=>y[3]&&y[0]!==k&&sharedLd(y[0])).map(y=>y[0])}return[]}
function ctxHold(k){if(!progOn()||PGCTX)return false;PGCTX=true;try{const pd=grpPeers(k).map(x=>{const it=curItem(x);if(!it)return null;const r=pgFor(x,it.rx,it.ssh);return r.load!=null&&!r.first&&r.decision!=='none'?r.decision:null}).filter(Boolean);return pd.length>0&&(pd.filter(d=>d==='up').length+1)*2<=pd.length+1}finally{PGCTX=false}}
function ctxAdj(k,n){if(!n||!progOn())return n;const pr=grpPeers(k);if(!pr.length)return n;
 if(n.kind==='est'){const v=wSrc().v,ref=pr.map(x=>{const c=v[x],t=Array.isArray(c)?Math.max(0,...c.filter(z=>z>0)):c>0?c:lastIn(x);return t>0?conv(t,'total','total'):null}).filter(Boolean);
  if(ref.length){const cap=Math.max(...ref);if(n.w>cap)return Object.assign({},n,{w:cap,ws:null,why:'New to you. Matched to the other exercises in this set, which use '+show(cap)+' '+state.unit+'. Start here and adjust.'})}}
 return n}
const nextFor=(k,rx0,ssh)=>ctxAdj(k,nextFor1(k,rx0,ssh));
function nextFor1(k,rx0,ssh){if(!progOn())return nextFor0(k,rx0);const it=location.hash.startsWith('#s-')?curItem(k)||{}:{},rx=it.rx||rx0||exInfo(k)[3],r=pgFor(k,rx,it.rx?it.ssh:ssh);
 if(!['main','comp','iso','power','cx'].includes(r.cls)||r.decision==='none')return null;if(r.first&&r.load==null)return ctxEst(k,rx)||estFor(k,rx0);if(r.load==null)return null;
 const kind={up:'up',reset:'back',stimulus:'back',gap:'back'}[r.decision]||'repeat',b=r.base||{};
 return{last:{d:r.lastD,rx:b.n&&b.sets?(/^\d+\s*x/i.test(rx)?b.sets+'x':'')+b.n:rx,w:b.load,ws:null},w:r.load,ws:null,rx:r.rx,kind,why:r.reason||'Same as last time.'}}
function nextFor0(k,rx0){const es=sorted().filter(e=>e.w&&e.w[k]>0&&inCtx(e));if(!es.length)return ctxEst(k,rx0)||estFor(k,rx0);const L=es[0],P=es[1],cv=(e,v)=>conv(v,entMode(e,k),wmOf(k));
 const lw=cv(L,L.w[k]),lws=L.ws&&L.ws[k]?L.ws[k].map(v=>v>0?cv(L,v):null):null,lrx=(L.rx&&L.rx[k])||rx0||exInfo(k)[3],sp=splitRx(lrx);
 const last={d:L.d,rx:lrx,w:lw,ws:lws},st=toKg(wStep(k)),same=P&&Math.abs(cv(P,P.w[k])-lw)<.05&&((P.rx&&P.rx[k])||rx0||exInfo(k)[3])===lrx;
 const repsOk=/^\d+(-\d+)?$/.test(sp.a);
 if(exLoad(k)>=.6)return{last,w:lw,ws:lws,rx:lrx,kind:'hold',why:'Hold here while your '+soreTxt()+' is sore.'};
 {const td=Object.keys(trainDays()).filter(x=>x<ymd()).sort().pop(),off=td?dayDiff(td,ymd())-1:0;if(off>=7){const f=off>=14?.8:.9,rd=v=>Math.max(st,Math.round(v*f/st)*st);return{last,w:rd(lw),ws:lws?lws.map(v=>v!=null?rd(v):null):null,rx:lrx,kind:'back',why:off+' days off, so start about '+Math.round((1-f)*100)+'% lighter.'}}}
 if(!same)return{last,w:lw,ws:lws,rx:lrx,kind:'repeat',why:'Repeat last time. Once the same weight and reps feel solid twice, go up.'};
 if(st/lw>.12&&repsOk){const nr=(sp.s!=null?sp.s+'x':'')+bump(sp.a,1);return{last,w:lw,ws:lws,rx:nr,kind:'reps',why:'Same weight twice. The next weight up is a big jump, so add 1 rep per set first.'}}
 return{last,w:lw+st,ws:lws?lws.map(v=>v!=null?v+st:null):null,rx:lrx,kind:'up',why:'Same weight and reps twice, so add one step.'}}
const rxL=r=>fx(r)+(/^\d+(-\d+)?$/.test(String(r).trim())?' reps':'');
const nxW=n=>(n.ws?n.ws.map(v=>v!=null?show(v):'–').join('/'):show(n.w))+' '+state.unit;
/* ---------- progression: glue between the pure engine and the app ---------- */
const progOn=()=>!state.noProg;
function pgSteps(){const u=state.unit,d=u==='kg'?{barLo:5,barUp:2.5,db:2,kb:4,stack:5}:{barLo:10,barUp:5,db:5,kb:8,stack:10},o=state.steps;return o&&o.u===u?Object.assign({},d,o):d}
function pgEx(k,rx0,sets0){const inf=exInfo(k),ar=inf[1],ld=inf[2]||'',pat=PAT[k],p=pgParse(rx0),cond=pat==='cond'||ar==='Cardio';let cls;
 if(!p||ar==='Mobility')cls='mob';else if(k==='kbcomplex')cls='cx';
 else if(p.kind==='mins')cls=cond?'steady':'mob';
 else if(p.kind==='rounds'||p.kind==='dist')cls=cond?'intv':'mob';
 else if(p.kind==='secs')cls='hold';
 else if(ld)cls=pat==='power'?(p.n>5?(p.n>=13?'iso':'comp'):'power'):['squat','hinge','pushh','pushv','pull','lunge'].includes(pat)?(ld==='bar'?'main':'comp'):'iso';
 else cls='bw';
 const hk=HARDER[k]&&META[HARDER[k]]?HARDER[k]:null,hp=hk?pgParse(META[hk][3]):null;
 return{rx0,sets0,cls,eq:ld==='bar'?'bar':ld==='stack'?'stack':ld==='pair'||ld==='one'?(/^(kb|swingkb)/.test(k)?'kb':'db'):'',upper:['Chest','Back','Shoulders','Arms'].includes(ar),cap:cls==='hold'?(/side|copen|plank1/.test(k)?45:60):undefined,harder:hk,harderN:hp?hp.n:undefined}}
function exLoadRec(k,rec){const a=(META[k]||[])[1],j=JS[k];return Math.max(0,...Object.keys(rec||{}).filter(z=>SORE[z]).map(z=>{const y=SPAR[z]||z;return(j?(j[y]||0):(y==='knee'||y==='ankle')&&IMPACT.has(k)?1:SORE[z][1][a]||0)*SEVF[rec[z]||0]}))}
/* the prescription this exercise was last done at, so history is judged against what was asked of it, not the library default */
function pgLastItem(k){const l=(pgIndex()[k]||[]).slice(-1)[0],e=l&&state.hist.find(x=>x.ts===l.ts),it=e&&pgItem(e,k);return it||{rx:exInfo(k)[3],ssh:null}}
function pgItem(e,k){for(const it of itemsOf0(e.s,e.lvl!=null?e.lvl:!!e.simple)){if(it.ss){const x=it.items.find(y=>y[0]===k);if(x)return{rx:x[2],ssh:it.ss}}else if(it[0]===k)return{rx:it[2],ssh:null}}return null}
/* every logged exposure of every exercise, built once per change of the history. Older entries have no sets: they count as done as written, with their logged weights. */
function pgIndex(){if(PGC)return PGC;const m={};
 for(const e of histAsc()){if(!S[e.s]||String(e.s).startsWith('cd-'))continue;
  const keys=new Set(e.sets?Object.keys(e.sets):exOfEntry(e));if(e.w)for(const k in e.w)keys.add(k);
  const rec=sdRec(e.d),sw=e.sw?Object.values(e.sw):[];
  for(const k of keys){if(!META[k]&&!(state.cex&&state.cex[k]))continue;let sets;
   if(e.sets&&e.sets[k])sets=e.sets[k].map(x=>[x[0],x[1]||0]);
   else if(e.rx&&e.rx[k]){const it=pgItem(e,k),rx=e.rx[k],p=pgParse(rx);if(!p||!(p.n>0||p.kind==='rounds'))continue;
    const cnt=p.kind==='mins'?1:p.kind==='rounds'?p.sets:setsOf(rx,it&&it.ssh);sets=Array.from({length:cnt},()=>[p.kind==='rounds'?1:p.n,0])}
   const wl=e.ws&&e.ws[k],w1=e.w&&e.w[k]>0?e.w[k]:0;
   if(sets)sets=sets.map((s,i)=>[s[0],wl?(wl[i]>0?wl[i]:wl[wl.length-1]||0):w1||s[1]]);
   if(state.pgReset&&state.pgReset[k]&&e.d<state.pgReset[k])continue;
   (m[k]=m[k]||[]).push({d:e.d,ts:e.ts,g:S[e.s].g||'',sets,ap:!sets,loads:wl||(w1?[w1]:[]),mode:entMode(e,k),nc:!!(e.lvl!=null||e.simple||sw.includes(k)||e.dl||rec&&exLoadRec(k,rec)>=.6)})}}
 for(const k in m)m[k].sort((a,b)=>a.d<b.d?-1:a.d>b.d?1:a.ts-b.ts);
 return PGC=m}
let _pdk=null;
function pgDayKind(){const h=state.hist,k=ymd()+'|'+h.length+'|'+(h.length?h[h.length-1].ts:0)+'|'+JSON.stringify(state.soreDays||0).length;if(_pdk&&_pdk.k===k)return _pdk.v;let v='normal';try{v=dayInfo(false).kind}catch(e){}_pdk={k,v};return v}
function pgB(){const t=ymd();if(!PGB||PGB.t!==t)PGB={t};return PGB}
const STR_G=['lower','upper','full'],PG_AREAS=['Legs','Glutes','Chest','Back','Shoulders','Arms','Core'];
function pgWeeks(){const c={};for(const e of state.hist){const s=S[e.s];if(!s||String(e.s).startsWith('cd-')||!STR_G.includes(s.g))continue;const m=pgMon(e.d);c[m]=(c[m]||0)+1}return Object.keys(c).filter(m=>c[m]>=2).sort()}
function pgBlockNow(){const b=pgB();if(b.blk===undefined)b.blk=progOn()&&state.blk!==0?pgBlock(pgWeeks(),b.t,state.blk||4,state.blkAt):null;return b.blk}
const pgDeloadNow=()=>progOn()&&(!!(state.dlUntil&&state.dlUntil>=ymd())||!!(pgBlockNow()&&pgBlockNow().deload));
/* hard sets per area, this week and the week before */
function pgVolAll(){const b=pgB();if(b.vol!==undefined)return b.vol;const t=b.t,ix=pgIndex(),v1={},v2={};
 for(const k in ix){const a=exInfo(k)[1];if(!PG_AREAS.includes(a))continue;for(const x of ix[k]){const g=dayDiff(x.d,t),n=x.sets?x.sets.length:3;if(g>=0&&g<=6)v1[a]=(v1[a]||0)+n;else if(g>=7&&g<=13)v2[a]=(v2[a]||0)+n}}
 const first=state.hist.length?histAsc()[0].d:t;b.vol=pgVolState(v1,v2,pgVolBand(state.goal&&state.goal.main),PG_AREAS);if(dayDiff(first,t)<14)b.vol.low=[];return b.vol}
function covTilt(id){if(!progOn()||!S[id])return 0;const v=pgVolAll();if(!v.low.length)return 0;return Math.min(2,Math.floor(sessEx(id).filter(k=>v.low.includes(exInfo(k)[1])).length/2))}
function pgHoldWhy(k,cls){if(exLoad(k)>=.6)return'your '+soreTxt()+' is sore today.';const d=pgDayKind();if(d==='easy')return'today is an easy day.';if(d==='rest'||d==='restsug')return'today is a rest day.';if(d==='back')return'you are easing back in.';
 if(cls==='iso'){const a=exInfo(k)[1];if(pgVolAll().high.includes(a))return'your weekly '+a.toLowerCase()+' volume is already high.'}return''}
/* a back-to-back set moves up together: when this exercise is ready for more weight but another loaded one in the set is not, hold reps and weight */
let PGCTX=false;
function pgFor(k,rx0,ssh,today,free){let r=pgFor0(k,rx0,ssh,today,free,'');
 if(!free&&!PGCTX&&r.decision==='up'&&ctxHold(k))r=pgFor0(k,rx0,ssh,today,free,'most of the exercises in this set are not ready for more weight. A set moves up together.');return r}
function pgFor0(k,rx0,ssh,today,free,gh){today=today||ymd();const mode=wmOf(k),ex=pgEx(k,rx0,setsOf(rx0,ssh)),h=free?'':pgHoldWhy(k,ex.cls)||gh,dl=!free&&pgDeloadNow(),G=ctxG(),key=[G,k,rx0,ssh,today,mode,state.unit,h,dl,free,JSON.stringify(state.steps||0),state.goal&&state.goal.main,!!state.small].join('|');
 PGM=PGM||new Map();if(PGM.has(key))return PGM.get(key);
 const r=pgPrescribe(ex,{today,unit:state.unit,mode,goal:state.goal&&state.goal.main,steps:pgSteps(),small:!!state.small,holdWhy:h,deload:dl,hist:(pgIndex()[k]||[]).filter(x=>!G||x.g===G)});r.cls=ex.cls;PGM.set(key,r);return r}
function progRx(sid,k,rx,ssh){if(!progOn()||!S[sid]||S[sid].cw)return null;if(canLv(sid)&&curLv(sid)!==S[sid].lv)return null;if(Object.values(dswToday()[sid]||{}).includes(k))return null;const r=pgFor(k,rx,ssh);return r.decision==='none'?null:r.rx}
function curItem(k){if(!curSid||!S[curSid])return null;for(const it of itemsOf(curSid,curLv(curSid))){if(it.ss){const x=it.items.find(y=>y[0]===k);if(x)return{rx:x[2],ssh:it.ss}}else if(it[0]===k)return{rx:it[2],ssh:null}}return null}
/* the small mark on an exercise row: up when the target is higher than last time, down when lower */
function pgMark(k,rx0,ssh){if(!progOn()||(state.rxo||{})[curSid+'|'+k])return'';const sw=Object.values(dswToday()[curSid]||{}).includes(k);if(sw||canLv(curSid)&&curLv(curSid)!==S[curSid].lv)return'';const r=pgFor(k,rx0,ssh);return r.decision==='none'?'':r.mark==='up'?'up':r.mark==='down'?'down':''}
const pgMkH=m=>m?`<i class="pgm${m==='down'?' dn':''}" aria-hidden="true">${m==='up'?'↑':'↓'}</i>`:'';
/* what is logged when a workout is finished: every exercise as written, with the shown weight, unless the person changed it */
function pgLog(a,day){const sets={},w={};
 const walk=(its,ssh)=>{for(const x of its){if(x.ss){walk(x.items,x.ss);continue}const k=x[0];if(!exInfo(k)||exInfo(k)[1]==='Mobility')continue;
  const rx=rxOf(a.sid,k,x[2],ssh),p=pgParse(rx);if(!p||p.max&&!p.n)continue;
  const cnt=p.kind==='mins'?1:p.kind==='rounds'?p.sets:setsOf(rx,ssh),n=p.kind==='rounds'?1:p.n,v=a.v&&a.v[k];let L=Array(cnt).fill(0);
  if(Array.isArray(v)){const last=v.filter(z=>z>0).pop()||0;L=L.map((_,i)=>v[i]>0?v[i]:last)}
  else if(v>0)L=L.map(()=>v);
  else if(x[3]&&progOn()){const r=pgFor(k,x[2],ssh,day);if(r.load!=null){L=L.map(()=>r.load);w[k]=r.load}}
  sets[k]=L.map(l=>[n,l])}};
 walk(itemsOf(a.sid,curLv(a.sid)),null);return{sets,w}}
function blockH(){const b=pgBlockNow();if(!progOn()||state.blk===0&&!(state.dlUntil>=ymd()))return'';if(state.dlUntil>=ymd()||b&&b.deload)return'<p class="sub">Easy week. Same exercises, lighter.</p>';return b&&b.n>0?`<p class="sub">Week ${b.week} of ${b.of}</p>`:''}
function earlyH(){if(!progOn()||pgDeloadNow()||state.dlNo&&state.dlNo>addD(ymd(),-7))return'';const b=pgB();
 if(b.early===undefined){const t=b.t,ix=pgIndex();let n=0;for(const k in ix){const l=ix[k][ix[k].length-1];if(!l||dayDiff(l.d,t)>21)continue;const li=pgLastItem(k),r=pgFor(k,li.rx,li.ssh,t,true);if(r.stallD&&dayDiff(r.stallD,t)<=14)n++}
  b.early=pgEarly(n,[0,1,2,3,4,5,6].filter(i=>Object.keys(soreDay(addD(t,-i))).some(z=>SORE[z])).length)}
 return b.early?`<div class="grp sorebar"><div class="r"><span class="m"><span class="t">Take an easy week?</span><span class="s">${esc(b.early)} A lighter week lets you recover, then targets carry on.</span></span></div><button class="r act" type="button" data-dlgo><span class="m">Start an easy week</span></button><button class="r act" type="button" data-dlno><span class="m">Not now</span></button></div>`:''}
function nextTimeRows(){if(!progOn())return[];const t=ymd(),es=state.hist.filter(e=>e.d===t&&e.sets&&S[e.s]&&e.lvl==null&&!e.simple).sort((a,b)=>b.ts-a.ts),out=[];
 for(const e of es){const seen=new Set();PGG=S[e.s].g||null;try{for(const k in e.sets){if(seen.has(k)||out.some(o=>o.k===k&&o.g===PGG))continue;seen.add(k);const it=pgItem(e,k);if(!it)continue;const r=pgFor(k,it.rx,it.ssh,t,true);if(r.decision==='none'||r.cls==='mob'||r.decision==='hold'||r.first)continue;
  const lg=e.sets[k],top=Math.max(0,...lg.map(x=>x[1]||0));if(!(r.n!==lg[0][0]||r.sets!==lg.length||r.load!=null&&top>0&&Math.abs(r.load-top)>.01))continue;
  out.push({k,g:PGG,s:e.s,h:`<div class="r"><span class="m"><span class="t">${esc(exName(k))}</span><span class="s">${esc(fx(r.rx))}${r.load!=null?' at '+show(r.load)+' '+state.unit+(wmOf(k)==='each'?' per hand':''):''} · ${esc(r.reason)}</span></span></div>`})}}finally{PGG=null}}
 return out}
function analysisRowH(){const n=nextTimeRows().length;return n?`<div class="sh"></div><div class="grp"><a class="r go" href="#analysis"><span class="m"><span class="t">Analysis</span><span class="s">${n} exercise${n===1?'':'s'} to change next time</span></span></a></div>`:''}
function vAnalysis(){const R=nextTimeRows();let h='<h1 class="lt">Analysis</h1><p class="sub">What changes next time, from the workouts you did today. Each exercise is judged within the kind of workout it was done in.</p>';
 if(!R.length)return{h:h+'<div class="sh"></div><div class="grp"><div class="r"><span class="s">Nothing to change yet. Finish a workout and it shows here.</span></div></div>'};
 const by=new Map();for(const r of R){if(!by.has(r.s))by.set(r.s,[]);by.get(r.s).push(r)}
 for(const[sid,rs]of by)h+=`<div class="sh">${esc(sName(sid))}</div><div class="grp">${rs.map(r=>r.h).join('')}</div>`;
 return{h}}
function e1Series(k,from){const o=[];for(const x of pgIndex()[k]||[]){if(!x.sets||from&&x.d<from)continue;let best=0;for(const s of x.sets){const w=s[1]||0;if(w>0&&s[0]>0&&s[0]<=12)best=Math.max(best,conv(w,x.mode,wmOf(k))*(1+s[0]/30))}if(best>0)o.push({e:{ts:x.ts,d:x.d},v:best})}return o}
function wTxt(k,rx0,short){const s=active&&active.sid===curSid?active:(state.pend&&state.pend[curSid]),v=s&&s.v[k],u=state.unit,lv=lastIn(k);
 if(Array.isArray(v)&&v.some(x=>x>0)){const full=v.map(x=>x>0?show(x):'–').join('/')+' '+u;if(short&&new Set(v.map(x=>x>0?show(x):'–')).size===1)return[show(v[0])+' '+u,'',full];if(short)return['Top '+show(Math.max(...v.filter(x=>x>0)))+' '+u,'',full];return[full,'',full]}if(v>0)return[show(v)+' '+u,''];{const n=nextFor(k,rx0);if(n)return[(n.kind==='est'?'Try ~':'Try ')+(n.kind==='reps'?fx(n.rx)+(/^\d/.test(n.rx)&&!/x/.test(n.rx)?' reps':'')+' · ':'')+nxW(n)+(n.kind==='up'?' ↑':n.kind==='back'?' ↓':''),' sug']}if(lv!=null)return['Last '+show(lv)+' '+u,' ph'];return['+ weight',' ph']}
function wChip(k,n,def,ssh,wonly){let[t,cls]=wTxt(k);if(t==='+ weight')t='Weight';
 return`<button class="v rxb wch${cls}" type="button" data-rxe="${k}" data-n="${esc(n)}" data-def="${esc(def)}" data-ld="1" data-ssh="${esc(ssh||'')}"${wonly?' data-wonly="1"':''} aria-label="Change weight for ${esc(n)}">${esc(t)}${PEN}</button>`}
function rxReadW(){const c=rxCtx;if(!c||!c.w)return;c.w.vals=c.w.vals.map((v,i)=>{const e=document.getElementById('wv'+i);return e?e.value:v})}
function wBlockH(){const c=rxCtx,k=c.k,u=state.unit,m=wmOf(k),w=c.w;const ns=c.w.ps?Math.max(1,(()=>{const e=document.getElementById('stS');return e?+e.textContent:setsOf(c.cur,c.ssh)})()):1;
 while(w.vals.length<ns)w.vals.push(w.vals[w.vals.length-1]||'');
 const row=(i,lab)=>`<div class="stp"><span>${lab}</span><div class="stepper"><button type="button" data-wst="${i}" data-d="-1" aria-label="Less weight"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><span class="wvb"><input id="wv${i}" class="wv" type="text" inputmode="decimal" autocomplete="off" value="${esc(w.vals[i]||'')}" placeholder="–" aria-label="${lab} in ${u}"><em>${u}</em></span><button type="button" data-wst="${i}" data-d="1" aria-label="More weight"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 2v10M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div></div>`;
 let h='';
 if(canToggle(k))h+=`<div class="stp"><span>Logged as</span><span class="choice"><button type="button" data-wm2="each" aria-pressed="${m==='each'}">Per hand</button><button type="button" data-wm2="total" aria-pressed="${m==='total'}">Total</button></span></div>`;
 if(w.ps){for(let i=0;i<ns;i++)h+=row(i,'Set '+(i+1))}else h+=row(0,'Weight');
 const lv=lastIn(k),ls=lastSetsIn(k);
 const nx=rxCtx&&rxCtx.nx;h+=nx?`<div class="nxb">${nx.last?`<p><b>Last time</b> · ${esc(fmtDay(nx.last.d))}: ${esc(rxL(nx.last.rx))} at ${esc((nx.last.ws?nx.last.ws.map(v=>v!=null?show(v):'–').join(' / '):show(nx.last.w))+' '+u)}${m==='each'?' per hand':''}</p>`:''}<p><b>Suggested</b>: ${esc(rxL(nx.rx))} at ${esc(nxW(nx))}${nx.kind==='up'?' ↑':''}. ${esc(nx.why)}</p>${nx.kind==='reps'&&!rxCtx.wonly?'<button class="lnk" type="button" data-usenx>Use suggested reps</button>':''}</div><p class="whint" id="whint"></p>`
 :`<p class="whint" id="whint">${lv!=null?'Last time: '+(ls?ls.map(x=>x!=null?show(x):'–').join(' / '):show(lv))+' '+u+(m==='each'?' per hand':''):''}</p>`;
 if(ldOf(k)==='bar'&&m!=='each')h+=`<p class="whint" id="wplates"></p>`;
 if(['bar','pair','one','stack'].includes(ldOf(k))&&state.warmMode!=='never')h+=`<p class="whint" id="wwarm" data-ld="${ldOf(k)}"></p>`;
 h+=`<button class="lnk" type="button" data-wps>${w.ps?'Same weight every set':'Different weight per set'}</button>`;
 return h}
/* plates to load on each side of a standard bar for a barbell weight: shown, never stored (DESIGN.md 4aa.3) */
const PLATES={kg:[25,20,15,10,5,2.5,1.25],lb:[45,35,25,10,5,2.5]},BAR={kg:20,lb:45};
function platesTxt(total){const u=state.unit==='lb'?'lb':'kg',bar=BAR[u];if(!(total>=bar))return'';if(Math.abs(total-bar)<1e-9)return'Empty '+bar+' '+u+' bar';
 let side=(total-bar)/2;const out=[];for(const p of PLATES[u])while(side>=p-1e-9){out.push(p);side=Math.round((side-p)*1000)/1000}
 const left=Math.round(side*2*100)/100;return'Each side of a '+bar+' '+u+' bar: '+out.join(' + ')+' '+u+(left>0?'. The plates cannot make the last '+left+' '+u:'')}
function wFit(){document.querySelectorAll('.wvb input.wv').forEach(e=>{const n=Math.max((e.value||e.placeholder||'').length,1);e.style.width=(n*0.62+0.2)+'em'})}
function wHint(){wFit();const pe=document.getElementById('wplates');if(pe){const pv=num((document.getElementById('wv0')||{}).value);pe.textContent=isNaN(pv)?'':platesTxt(pv);pe.hidden=!pe.textContent}
 const we=document.getElementById('wwarm');if(we&&rxCtx){const wv=num((document.getElementById('wv0')||{}).value),W=isNaN(wv)?[]:pgWarm(wv,we.dataset.ld,wStep(rxCtx.k),BAR[state.unit==='lb'?'lb':'kg']);we.textContent=W.length?'Warm-up first: '+W.map(x=>x[0]+' × '+fmt(x[1])).join(' · ')+' '+state.unit+'. Not logged.':'';we.hidden=!W.length}const e=document.getElementById('whint');if(!e||!rxCtx||rxCtx.w.ps)return;const v=num((document.getElementById('wv0')||{}).value);const h=isNaN(v)?'':hint(rxCtx.k,v);const base=e.dataset.base??(e.dataset.base=e.textContent);e.textContent=[h,base].filter(Boolean).join(' · ')}
function curEntry(){return state.hist.find(x=>String(x.ts)===hEdit)}
function entryTouch(e,k){e.ed=Date.now();if(k){const es=sorted().filter(x=>x.w&&x.w[k]>0);if(es[0]){state.last[k]=es[0].w[k];if(es[0].ws&&es[0].ws[k])state.lastsets[k]=es[0].ws[k];else delete state.lastsets[k]}}persist()}
function openRx(c){rxCtx=c;const cur=c.cur,p=splitRx(cur),dp=c.def?fx(c.def):'';
 if(c.he&&c.ld&&!c.w){const e=curEntry()||{},a=e.ws&&e.ws[c.k],v=e.w&&e.w[c.k];c.w={ps:!!a,vals:a?a.map(x=>x>0?show(x):''):v>0?[show(v)]:['']}}
 if(c.ld&&!c.w){const s=wSrc(),v=s.v[c.k],lv=lastIn(c.k),nx=c.he?null:nextFor(c.k,c.def),ls=nx&&nx.ws?nx.ws:lastSetsIn(c.k),ps=s.ps&&c.k in s.ps?s.ps[c.k]:Array.isArray(v)||!!ls,nv=nx?nx.w:lv;
  c.w={ps,vals:Array.isArray(v)?v.map(x=>x>0?show(x):''):v>0?[show(v)]:ls?ls.map(x=>x!=null?show(x):''):nv!=null?[show(nv)]:['']};c.nx=nx}
 panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">${esc(c.n)}</h2>${dp&&!c.wonly?`<p class="prx">${c.rx0&&c.rx0!==c.def?'Suggested':'Default'} ${esc(dp)}</p>`:''}</div>${X}</div>
${c.wonly?'':`${p.s!=null?`<div class="stp"><span>Sets</span><div class="stepper"><button type="button" data-st="s" data-d="-1" aria-label="Fewer sets"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><b id="stS">${p.s}</b><button type="button" data-st="s" data-d="1" aria-label="More sets"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 2v10M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div></div>`:''}
<div class="stp"><span>${/sec|min/.test(p.a)?'Time':/\dm\b|\dm$/.test(p.a)?'Distance':'Reps'}</span><div class="stepper"><button type="button" data-st="a" data-d="-1" aria-label="${/sec|min/.test(p.a)?'Less time':/\dm\b|\dm$/.test(p.a)?'Less distance':'Fewer reps'}"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><b id="stA" class="amt" aria-live="polite" data-raw="${esc(p.a)}">${esc(fx(p.a))}</b><button type="button" data-st="a" data-d="1" aria-label="${/sec|min/.test(p.a)?'More time':/\dm\b|\dm$/.test(p.a)?'More distance':'More reps'}"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 2v10M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div></div>`}
${c.ld?wBlockH():''}${distH(c)}
<div class="sheetb"><button class="btn" type="button" data-rxsave>Save</button>${!c.wonly&&c.def&&cur!==c.def?`<button class="btn lt2" type="button" data-rxreset>Reset to ${c.rx0&&c.rx0!==c.def?'suggested ':''}${esc(dp)}</button>`:''}</div>`;showOv();wHint()}
/* a typed weight outside 0.25 to 500 kg (0.5 to 1100 lb) is a typo: say so and keep the sheet open, never save it (DESIGN.md 4s) */
const W_MIN=.25,W_MAX=500,wInRange=kg=>isFinite(kg)&&kg>=W_MIN&&kg<=W_MAX;
function wCheck(){const c=rxCtx;if(!c||!c.ld)return true;const ins=[...document.querySelectorAll('#ov .panel .wv')];let bad=null;
 for(const e of ins){const v=String(e.value||'').trim();if(!v||v==='–')continue;const n=num(v);if(isNaN(n)||n===0)continue;if(!wInRange(toKg(n))){bad=e;break}}
 let note=document.getElementById('wbad');if(!bad){if(note)note.hidden=true;return true}
 if(!note){note=document.createElement('p');note.id='wbad';note.className='note';note.setAttribute('role','alert');const last=ins[ins.length-1].closest('.stp');last.after(note)}
 note.textContent='Check the weight: use '+(state.unit==='kg'?'0.25 to 500 kg':'0.5 to 1100 lb')+'.';note.hidden=false;bad.focus();bad.select&&bad.select();return false}
function saveW(){const c=rxCtx;if(!c||!c.ld)return;rxReadW();
 if(c.he){const e=curEntry();if(!e)return;const k=c.k,kg=c.w.vals.map(v=>{const n=num(v);return isNaN(n)||n<=0||!wInRange(toKg(n))?0:Math.round(toKg(n)*100)/100});e.w=e.w||{};
  if(c.w.ps){const se=document.getElementById('stS'),ns=se?+se.textContent:kg.length,a=kg.slice(0,ns);if(a.some(x=>x>0)){e.w[k]=Math.max(...a);(e.ws=e.ws||{})[k]=a}else{delete e.w[k];if(e.ws)delete e.ws[k]}}
  else{if(kg[0]>0)e.w[k]=kg[0];else delete e.w[k];if(e.ws)delete e.ws[k]}
  if(wmOf(k)==='each')(e.wm=e.wm||{})[k]='each';else if(e.wm)delete e.wm[k];entryTouch(e,k);return}const s=active&&active.sid===curSid?active:pendObj(curSid),k=c.k;s.ps=s.ps||{};
 const kg=c.w.vals.map(v=>{const n=num(v);return isNaN(n)||n<=0||!wInRange(toKg(n))?null:toKg(n)});
 if(c.w.ps){const ns=(()=>{const e=document.getElementById('stS');return e?+e.textContent:kg.length})();const a=kg.slice(0,ns);if(a.some(x=>x))s.v[k]=a;else delete s.v[k];s.ps[k]=true}
 else{if(kg[0])s.v[k]=kg[0];else delete s.v[k];s.ps[k]=false}
 if(active&&s===active)saveActive();else persist()}

function rxVal(){const s=document.getElementById('stS'),ae=document.getElementById('stA');if(!ae)return'';const a=(ae.dataset.raw||ae.textContent).trim()||'1';return s?s.textContent+'x'+a:a}
/* cardio distance (DESIGN.md 4aa.12): optional, in km (mi when weights are in lb), kept in km on the workout as dist */
const dUnit=()=>state.unit==='lb'?'mi':'km',KM_MI=1.609344,showD=km=>String(Math.round((dUnit()==='mi'?km/KM_MI:km)*100)/100),toKm=v=>dUnit()==='mi'?v*KM_MI:v;
const isCardio=k=>exInfo(k)[1]==='Cardio';
function distH(c){if(!isCardio(c.k)||!(c.he||(active&&c.sid===active.sid)))return'';const src=c.he?((curEntry()||{}).dist||{}):(active.dist||{}),v=src[c.k];
 return`<div class="stp"><span>Distance</span><span class="wvb"><input id="rdist" class="wv" type="text" inputmode="decimal" autocomplete="off" value="${v>0?esc(showD(v)):''}" placeholder="–" aria-label="Distance in ${dUnit()}, optional"><em>${dUnit()}</em></span></div><p class="whint">Optional. Shows your pace on Progress.</p>`}
function saveDist(c){const f=document.getElementById('rdist');if(!f)return;const v=num(f.value),km=isNaN(v)||v<=0||v>500?0:Math.round(toKm(v)*1000)/1000;
 const tgt=c.he?curEntry():active;if(!tgt)return;tgt.dist=tgt.dist||{};if(km)tgt.dist[c.k]=km;else delete tgt.dist[c.k];if(!Object.keys(tgt.dist).length)delete tgt.dist;if(c.he)entryTouch(tgt);else saveActive()}
function setRx(v){v=oneRx(v);const c=rxCtx;saveW();saveDist(c);if(c.wonly){closeOv(true);refresh();return}
 if(c.he){const e=curEntry();if(e&&v){if(c.x){const x=(e.x||[]).find(y=>y[0]===c.k);if(x)x[2]=v}else{e.rx=e.rx||{};if(v===c.def)delete e.rx[c.k];else e.rx[c.k]=v}entryTouch(e)}closeOv(true);refresh();return}if(c.warm){state.warm=Math.min(60,Math.max(1,parseInt(v)||10));persist()}else if(c.di!=null){draft.items[c.di][1]=v}else{const key=c.sid+'|'+c.k;if(v===c.def)delete state.rxo[key];else state.rxo[key]=v;persist()}closeOv(true);refresh()}

/* new exercise */
let nex={a:'Legs',l:'',m:[]};
let nexStash=null,nexInit='';
const nexSnap=()=>{const v=id=>{const e=document.getElementById(id);return e?e.value.trim():''};return JSON.stringify([v('nen'),v('ner'),v('nec'),nex.a,nex.l])};
function userClose(){if(onbLock)return;
 if(!ov.hidden&&panel.querySelector('[data-soreok]')&&JSON.stringify(soreDraft)!==soreInit){confirmBox('Discard your changes?','The soreness you marked has not been saved.','Discard','data-sdisc','Keep editing','data-skeep');return}
 if(!ov.hidden&&document.getElementById('fbt')&&document.getElementById('fbt').value.trim()){fbStash=document.getElementById('fbt').value;confirmBox('Discard this message?','It has not been sent.','Discard','data-fbdisc','Keep editing','data-fbkeep');return}
if(!ov.hidden&&document.getElementById('bw')&&bodySnap()!==bodyInit){bodyStash={bd:(document.getElementById('bd')||{}).value,v:{}};panel.querySelectorAll('input[id]').forEach(i=>{bodyStash.v[i.id]=i.value});confirmBox('Discard this entry?','It has not been saved yet.','Discard','data-bdisc','Keep editing','data-bkeep');return}
 if(!ov.hidden&&panel.querySelector('[data-gsave]')&&JSON.stringify(gDraft)!==gInit){confirmBox('Discard your changes?','Your plan has not been saved yet.','Discard','data-gdisc','Keep editing','data-gkeep');return}
 if(!ov.hidden&&document.getElementById('nen')&&nexSnap()!==nexInit){const v=id=>document.getElementById(id).value;nexStash={n:v('nen'),r:v('ner'),c:v('nec')};confirmBox('Discard this exercise?','It has not been saved yet.','Discard','data-nexdisc','Keep editing','data-nexkeep');return}closeOv()}
function openNewEx(err,st){const v=id=>{const e=document.getElementById(id);return e?e.value:''};const keep=st||{n:v('nen'),r:v('ner')||'3x10',c:v('nec')};
 panel.innerHTML=`<div class="grab"></div><div class="ph"><h2 id="ovt">New exercise</h2>${X}</div>
<p class="lbl">Name</p><input class="fld2" id="nen" autocomplete="off" placeholder="For example: Sandbag carry" value="${esc(keep.n)}">
<p class="lbl">Body area</p><div class="chips wrapc">${chipsH('data-nea',AREAS,nex.a)}</div>
<p class="lbl">Main muscles (optional)</p><div class="chips wrapc">${Object.keys(MUSCLES).map(m=>`<button class="chip" type="button" data-nemu="${m}" aria-pressed="${(nex.m||[]).includes(m)}">${MUSCLES[m]}</button>`).join('')}</div> <p class="lbl">Equipment</p><div class="chips wrapc">${LOADS.map(([l,t])=>`<button class="chip" type="button" data-nel="${l}" aria-pressed="${nex.l===l}">${t}</button>`).join('')}</div>
<p class="lbl">Default sets and reps</p><input class="fld2" id="ner" autocomplete="off" value="${esc(keep.r)}" placeholder="3×10 or 3×30s">
<p class="lbl">Form notes (optional, one per line)</p><textarea class="fld2" id="nec" rows="3">${esc(keep.c)}</textarea>
${err?`<p class="err">${esc(err)}</p>`:''}<div class="sheetb"><button class="btn" type="button" data-nesave>Save exercise</button></div>`;showOv();if(!st&&!err)nexInit=nexSnap()}

/* ---------- per-set weights ---------- */
const setsOf=(rx,ssh)=>{let m=String(rx).match(/^(\d+)\s*x/i);if(m)return Math.max(1,Math.min(8,+m[1]));return ssh?Math.max(1,Math.min(8,ssN(ssh))):3};
const lastSetsIn=k=>{if(ctxG()){const e=lastE(k),a=e&&e.ws&&e.ws[k];return a&&a.length?a.map(v=>v>0?conv(v,entMode(e,k),wmOf(k)):null):null}const a=state.lastsets[k];if(!a||!a.length)return null;const fm=state.lastm[k]||(ldOf(k)==='pair'?'each':'total');return a.map(v=>v>0?conv(v,fm,wmOf(k)):null)};
const PEN='<svg class="pen" width="12" height="12" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4zM14 6l4 4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
let openK=null;

/* ---------- progress ---------- */
let progR=null;
const RANGES=[['1w','7 days',7],['4w','4 weeks',28],['3m','3 months',91],['1y','1 year',365],['all','All',0]];
function useSpan(){const h=histAsc();return h.length?dayDiff(h[0].d,ymd())+1:0}
function rangesAvail(){const n=useSpan();const r=RANGES.filter(x=>x[2]&&(x[2]<n||x===RANGES.find(y=>y[2]&&y[2]>=n)));if(n>91)r.push(RANGES[4]);return r.length?r:[RANGES[0]]}
function curRange(){const av=rangesAvail();if(progR&&av.some(x=>x[0]===progR))return progR;const n=useSpan();return(av.find(x=>x[2]&&x[2]>=n)||av[av.length-1])[0]}
const entMode=(e,k)=>e.wm&&e.wm[k]?'each':'total';
let _haK=null,_haA=null,_haV=null;
const histAsc=()=>{const h=state.hist,k=h.length+':'+(h.length?h[0].ts+':'+h[h.length-1].ts:'');if(_haA!==h||_haK!==k){_haA=h;_haK=k;_haV=[...h].sort((a,b)=>a.ts-b.ts)}return _haV};
function rangeStart(){const r=RANGES.find(x=>x[0]===curRange());if(!r[2]){const h=histAsc();return h.length?h[0].d:ymd()}const d=new Date();d.setDate(d.getDate()-r[2]+1);return ymd(d)}
function exSeries(k,from){const o=[];for(const e of histAsc())if(e.w&&e.w[k]>0&&(!from||e.d>=from)){const m=entMode(e,k),cv=v=>v>0?conv(v,m,wmOf(k)):null;o.push({e,v:cv(e.w[k]),sets:e.ws&&e.ws[k]?e.ws[k].map(cv):null})}return o}
/* exercise trends compare like with like (DESIGN.md 4ab.8). Each session with a weight gets its top weight (v), an estimated
   one-rep max from its best set of 12 reps or fewer (s, Epley) and a light flag: a deload, a swap, an easier level, a sore day
   (pgIndex's nc) or rated Easy. Light sessions are drawn faint and left out of the change. g limits it to one kind of workout */
const KINDN={full:'Full body',lower:'Lower',upper:'Upper',core:'Core',func:'Functional',cond:'Conditioning',cardio:'Cardio',intervals:'Intervals',mobility:'Mobility'};
function trendOf(k,from,g){const ix={};for(const x of pgIndex()[k]||[])ix[x.ts]=x;const u=wmOf(k);
 return exSeries(k,from).filter(p=>!g||(S[p.e.s]&&S[p.e.s].g===g)).map(p=>{const x=ix[p.e.ts],m=entMode(p.e,k);let best=0,sets=null;
  if(x&&x.sets){sets=x.sets.map(([r,w])=>[r,w>0?conv(w,x.mode||m,u):0]);for(const[r,w]of sets)if(w>0&&r>0&&r<=12)best=Math.max(best,w*(1+r/30))}
  return Object.assign(p,{s:best||0,rs:sets,light:!!((x&&x.nc)||p.e.eff===0||p.e.dl),g:(S[p.e.s]||{}).g||''})})}
/* the change: the median of the last (up to) 3 comparable sessions against the median of the first (up to) 3, in percent of
   estimated strength; top weight when no reps were logged. null when fewer than 2 comparable sessions */
function trendCh(pts){const c=pts.filter(p=>!p.light),by=c.every(p=>p.s>0)?'s':'v';if(c.length<2)return null;const n=Math.min(3,Math.floor(c.length/2)),med=l=>{const v=l.map(p=>p[by]).sort((x,y)=>x-y),h=v.length>>1;return v.length%2?v[h]:(v[h-1]+v[h])/2},a=med(c.slice(0,n)),b=med(c.slice(-n));
 const days=dayDiff(c[0].e.d,c[c.length-1].e.d),span=days>=14?Math.round(days/7)+' weeks':Math.max(1,days)+' day'+(days===1?'':'s');
 return{pct:a>0?Math.round((b/a-1)*100):0,by,span,c}}
const trendTxt=(t,html)=>{if(!t)return'Not enough similar sessions yet';const w=t.by==='s'?'Strength':'Top weight',p=Math.abs(t.pct);
 return t.pct>0?(html?`<span class="up">${w} up ${p}%</span>`:`${w} up ${p}%`)+' over '+t.span:t.pct<0?`${w} down ${p}% over ${t.span}`:`${w} the same over ${t.span}`};
const catOf=e=>{const s=S[e.s];if(!s||String(e.s).startsWith('cd-')||s.g==='mobility')return'Mobility and stretching';if(['lower','upper','full'].includes(s.g))return'Strength';if(['cardio','intervals'].includes(s.g))return'Cardio';return'Core and functional'};
const wkStart=ds=>memo('w'+ds,()=>{const d=pday(ds);d.setDate(d.getDate()-((d.getDay()+6)%7));return ymd(d)});
const shortD=ds=>{const y=ymd().slice(0,4);return memo('s'+ds+y,()=>pday(ds).toLocaleDateString(undefined,{day:'numeric',month:'short',...(ds.slice(0,4)!==y?{year:'numeric'}:{})}))};
function rangeCtl(){const av=rangesAvail(),n=useSpan(),cr=curRange();if(av.length<2)return`<p class="note" style="margin:0 16px 10px">${n?'Since you started, '+n+' day'+(n===1?'':'s')+' ago. Longer views appear as you log more.':'Log a workout to see your progress.'}</p>`;
 return`<div class="pr"><span class="choice${av.length>2?' sm':''}">${av.map(([k,l])=>`<button type="button" data-pr="${k}" aria-pressed="${cr===k}">${l}</button>`).join('')}</span></div>`}
function weekBars(es,from,byDay){const today=ymd();let w=byDay?from:wkStart(from);const weeks=[];while(w<=today){weeks.push(w);const d=pday(w);d.setDate(d.getDate()+(byDay?1:7));w=ymd(d)}
 const _cm={};for(const e of es){const k=byDay?e.d:wkStart(e.d);_cm[k]=(_cm[k]||0)+1}const cnt=weeks.map(x=>_cm[x]||0),mx=Math.max(byDay?2:4,...cnt),W=chW(),H=156,L=24,B=28,T=10,pw=W-L-4,ph=H-B-T,bw=pw/weeks.length,gap=Math.min(6,bw*.3);
 let g='';for(const t of[0,Math.round(mx/2),mx]){const y=T+ph-ph*t/mx;g+=`<line x1="${L}" x2="${W}" y1="${y}" y2="${y}" class="gl"/><text x="${L-6}" y="${y+4}" class="ax" text-anchor="end">${t}</text>`}
 weeks.forEach((x,i)=>{const h=ph*cnt[i]/mx,X=L+i*bw+gap/2,bwi=Math.max(1.5,bw-gap),r=Math.min(4,bwi/2);const tip=`${byDay?pday(x).toLocaleDateString(undefined,{weekday:'short',day:'numeric',month:'short'}):'Week of '+shortD(x)}: ${cnt[i]} workout${cnt[i]===1?'':'s'}`;
  if(cnt[i])g+=`<path class="bx" style="--i:${i}" d="M${X},${T+ph}V${T+ph-h+r}q0,-${r} ${r},-${r}h${bwi-2*r}q${r},0 ${r},${r}V${T+ph}z"/>`;
  g+=`<rect x="${L+i*bw}" y="${T}" width="${bw}" height="${ph}" fill="transparent" data-tip="${esc(tip)}"/>`});
 const lab=byDay&&weeks.length<=10?weeks.map((_,i)=>i):[0,Math.floor((weeks.length-1)/2),weeks.length-1].filter((v,i,a)=>a.indexOf(v)===i);
 const ends=!(byDay&&weeks.length<=10)&&lab.length>1;
 for(const i of lab){const first=ends&&i===lab[0],last=ends&&i===lab[lab.length-1];g+=`<text x="${first?L:last?W:L+i*bw+bw/2}" y="${H-4}" class="ax" text-anchor="${first?'start':last?'end':'middle'}">`+`${esc(byDay&&weeks.length<=10?String(pday(weeks[i]).getDate()):shortD(weeks[i]))}</text>`}
 return`<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="Workouts per week">${g}</svg>`}
function chW(){const a=document.getElementById('app');if(!a)return 340;const c=getComputedStyle(a),w=a.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight)-32;return Math.max(288,Math.round(w))}
function lineChart(pts,unit,nb){if(!pts.length)return'';const W=chW(),H=170,L=34,B=22,T=12,R=10,pw=W-L-R,ph=H-B-T;
 const t0=pts[0].e.ts,t1=pts[pts.length-1].e.ts,span=Math.max(1,t1-t0),vs=pts.map(p=>p.v),lo0=Math.min(...vs),hi0=Math.max(...vs),pad=Math.max(1,(hi0-lo0)*.15),lo=Math.max(0,lo0-pad),hi=hi0+pad;
 const X=p=>pts.length===1?L+pw/2:L+pw*(p.e.ts-t0)/span,Y=v=>T+ph-ph*(v-lo)/(hi-lo);let g='';
 for(const t of[lo,(lo+hi)/2,hi]){const y=Y(t);g+=`<line x1="${L}" x2="${W-R}" y1="${y}" y2="${y}" class="gl"/><text x="${L-6}" y="${y+4}" class="ax" text-anchor="end">${esc(show(t)?fmt(+show(t)):'')}</text>`}
 g+=`<polyline class="ln" pathLength="1000" points="${pts.map(p=>X(p)+','+Y(p.v)).join(' ')}"/>`;
 const best=nb?NaN:Math.max(...vs);
 pts.forEach(p=>{const tip=p.tip||`${shortD(p.e.d)}: ${p.sets?p.sets.map(v=>v>0?show(v):'–').join(' / '):show(p.v)} ${unit}`;g+=`<circle class="pt${p.v===best&&!p.light?' best':''}${p.light?' lt':''}" cx="${X(p)}" cy="${Y(p.v)}" r="4"/><circle cx="${X(p)}" cy="${Y(p.v)}" r="14" fill="transparent" data-tip="${esc(tip)}"/>`});
 g+=`<text x="${L}" y="${H-6}" class="ax">${esc(shortD(pts[0].e.d))}</text><text x="${W-R}" y="${H-6}" class="ax" text-anchor="end">${esc(shortD(pts[pts.length-1].e.d))}</text>`;
 return`<svg class="ch" viewBox="0 0 ${W} ${H}" role="img" aria-label="Top weight per session">${g}</svg>`}
function spark(pts){if(pts.length<2)return'';const vs=pts.map(p=>p.v),lo=Math.min(...vs),hi=Math.max(...vs),r=hi-lo||1,t0=pts[0].e.ts,sp=pts[pts.length-1].e.ts-t0||1;
 return`<svg class="sp" viewBox="0 0 64 24" aria-hidden="true"><polyline pathLength="100" points="${pts.map(p=>(2+60*(p.e.ts-t0)/sp)+','+(21-18*(p.v-lo)/r)).join(' ')}"/></svg>`}
const sgn=v=>(v>0?'+':v<0?'−':'')+fmt(Math.abs(v));
let progAll=false;
/* muscles worked (DESIGN.md 4ab.7, was 4aa.10): an anatomical front and back outline, one region per muscle in MUSCLES,
   shaded by hard sets in the period (a main muscle counts each set, a helping one half). Cardio and mobility count for none.
   Regions are drawn for the left side and mirrored; 'c' marks a centre piece drawn whole. Every region has a --mute outline (3:1 on the card) */
const MUS_FIG={front:[['traps','34,23 30,27 37,27'],['sdelt','24,28 19,31 17,39 21,42 23,36'],['fdelt','24,28 30,27 31,36 27,40 23,36'],['chest','31,28 39.5,28 39.5,40 34,42 30,37'],['biceps','18,43 24,41 25,56 19,57'],['forearms','17,59 24,58 23,77 17,77'],
  ['abs','34,43 46,43 45.5,70 34.5,70','c'],['obliques','29,41 33,43 34,70 30,67 28.5,54'],['quads','29,74 37.5,76 37,106 31,109 28,92'],['adductors','37.5,76 39.6,76 39.6,98 37.2,95'],['calves','29.5,115 36.5,115 35.5,140 31,140']],
 back:[['traps','34,23 46,23 49,29 40,45 31,29','c'],['sdelt','22,29 19,31 17,39 21,42 24,38'],['rdelt','22,29 30.5,29 31,36 24,38'],['upback','31.5,31 39.6,45 39.6,51 31,47'],['lats','30,48 39.6,53 39,65 32,63 29,55'],['triceps','18,43 24,41 25,56 19,57'],['forearms','17,59 24,58 23,77 17,77'],
  ['lowback','35,65 45,65 45,75 35,75','c'],['glutes','30.5,77 39.6,77 39.6,92 31,92 29,84'],['hams','29.5,94 37.5,94 37,114 31,114'],['adductors','37.5,94 39.6,94 39.6,108 37.5,106'],['calves','29.5,117 36.5,117 36,132 33,141 30.5,132']]};
function musCounts(es){const ts=new Set(es.map(e=>e.ts)),ix=pgIndex(),c={},by={};
 for(const k in ix){const a=exInfo(k)[1];if(a==='Cardio'||a==='Mobility')continue;const mu=exMus(k);
  for(const x of ix[k]){if(!ts.has(x.ts))continue;const n=x.sets?x.sets.length:3,add=(m,v)=>{c[m]=(c[m]||0)+v;(by[m]=by[m]||{})[k]=(by[m][k]||0)+v};
   mu.main.forEach(m=>add(m,n));mu.help.forEach(m=>add(m,n/2))}}
 return{c,by}}
const setsTxt=v=>{const r=Math.round(v*2)/2;return fmt(r)+' hard set'+(r===1?'':'s')};
function musTip(m,C,from){const v=C.c[m]||0;if(!v)return`${MUSCLES[m]}: not worked since ${fmtDay(from)}.`;const top=Object.entries(C.by[m]||{}).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k])=>exName(k));return`${MUSCLES[m]}: ${setsTxt(v)} since ${fmtDay(from)}. Most from ${top.join(', ')}.`}
function musMap(C,from,label){const mx=Math.max(1e-9,...Object.keys(MUSCLES).map(m=>C.c[m]||0)),o=m=>(C.c[m]||0)>0?(.25+.75*(C.c[m]||0)/mx).toFixed(2):0;
 const mir=pts=>pts.split(' ').map(p=>{const[x,y]=p.split(',');return(80-x)+','+y}).join(' ');
 const P=(m,pts)=>`<polygon points="${pts}" class="mu" data-mus="${m}" data-tip="${esc(musTip(m,C,from))}" fill="${o(m)?'var(--acc)':'var(--track)'}" fill-opacity="${o(m)||1}" stroke="var(--mute)" stroke-width=".6" stroke-linejoin="round"/>`;
 const fig=(x,side)=>`<g transform="translate(${x} 0)"><circle cx="40" cy="12" r="8.5" fill="var(--track)" stroke="var(--mute)" stroke-width=".6"/><rect x="36.5" y="20" width="7" height="4" fill="var(--track)"/>`+MUS_FIG[side].map(([m,pts,c])=>P(m,pts)+(c?'':P(m,mir(pts)))).join('')+`</g>`;
 return`<svg class="amap" viewBox="0 0 180 156" role="img" aria-label="${esc(label)}">${fig(8,'front')}${fig(92,'back')}<text x="48" y="153" class="ax" text-anchor="middle" style="font-size:7px">Front</text><text x="132" y="153" class="ax" text-anchor="middle" style="font-size:7px">Back</text></svg>`}
function musTxtList(C){const l=Object.keys(MUSCLES).filter(m=>C.c[m]>0).sort((a,b)=>C.c[b]-C.c[a]);return l.length?l.map(m=>MUSCLES[m]+' '+setsTxt(C.c[m])).join(', '):'None yet'}
/* the training review (DESIGN.md 4ab.9): after 14 days and 6 workouts, then every 2 weeks. Rule-based and on the phone only.
   revDue() is the current review's date, or null before the first; revFirst() is when the first one comes */
const revWk=()=>state.hist.filter(e=>S[e.s]&&!String(e.s).startsWith('cd-')).sort((a,b)=>a.ts-b.ts);
function revFirst(){const h=revWk();if(!h.length)return null;const a=addD(h[0].d,14),b=h.length>=6?h[5].d:null;return b?(a>b?a:b):null}
function revDue(){const f=revFirst(),t=ymd();if(!f||f>t)return null;return addD(f,14*Math.floor(dayDiff(f,t)/14))}
/* up to 3 findings from the last 14 days, each [sentence, what it is based on, action html] */
function revFindings(){const t=ymd(),from=addD(t,-13),h=revWk(),rec=h.filter(e=>e.d>=from),out=[];
 const act=(href,txt,attr)=>attr?`<button class="lnk" type="button" ${attr}>${esc(txt)}</button>`:`<a class="lnk" href="${href}">${esc(txt)}</a>`;
 /* a workout that felt easy the last 3 times: a harder level, or a related workout when it is already at the top */
 const ids=[...new Set(rec.map(e=>e.s))].filter(id=>!S[id].cw);
 for(const id of ids){const l3=h.filter(e=>e.s===id).slice(-3);if(l3.length<3||!l3.every(e=>e.eff===0))continue;const lv=curLv(id),nm=sName(id);
  if(lv!=null&&lv<3){out.push([`${nm} felt easy the last 3 times. Try it at a harder level.`,'Based on "How hard was it?" for your last 3 sessions.',act('','Make it harder','data-revlv="'+id+'"')]);break}
  const alt=Object.keys(S).find(x=>x!==id&&!S[x].cw&&!x.startsWith('cd-')&&S[x].g===S[id].g&&(S[x].lv||2)>=3&&!hidden(x)&&eqFits(x,state.ans||{}));
  if(alt){out.push([`${nm} felt easy the last 3 times. ${sName(alt)} is a harder workout of the same kind.`,'Based on "How hard was it?" for your last 3 sessions.',act('#s-'+alt,'Open '+sName(alt))]);break}}
 /* muscles below the weekly range for the goal, two weeks running */
 try{const v=pgVolAll();if(v.low&&v.low.length){const a=v.low.slice(0,2).map(x=>x.toLowerCase()).join(' and ');out.push([`Your ${a} got fewer hard sets than your goal needs, two weeks running.`,'Based on the hard sets logged this week and last week.',act('','Find exercises for '+v.low[0].toLowerCase(),'data-revlib="'+esc(v.low[0])+'"')])}}catch(e){}
 /* the exercise that moved least, and the one that moved most, over comparable sessions */
 const ks=[...new Set(rec.flatMap(e=>Object.keys(e.w||{}).filter(k=>e.w[k]>0)))],tr=ks.map(k=>({k,t:trendCh(trendOf(k,addD(t,-41)))})).filter(x=>x.t&&x.t.c.length>=4);
 const st=tr.filter(x=>x.t.pct<=0).sort((a,b)=>a.t.pct-b.t.pct)[0];
 if(st)out.push([`${exName(st.k)} has not moved in ${st.t.span}. A swap for a few weeks can restart progress.`,`Based on ${st.t.c.length} comparable sessions.`,act('#p-'+st.k,'See '+exName(st.k))]);
 /* the weekly plan over the last two full weeks */
 if(goalOn()){const tg=target(),w0=wkStart(t),wk=[addD(w0,-14),addD(w0,-7)].map(w=>h.filter(e=>e.d>=w&&e.d<addD(w,7)).length),met=wk.filter(n=>n>=tg).length;
  out.push([met===2?`You kept your weekly plan both of the last 2 weeks.`:`You kept your weekly plan in ${met} of the last 2 weeks.`,`Based on ${wk.join(' and ')} workouts against a plan of ${tg}.`,act('#menu','See this week')])}
 const up=tr.filter(x=>x.t.pct>0).sort((a,b)=>b.t.pct-a.t.pct)[0];
 if(up)out.push([`${exName(up.k)}: ${trendTxt(up.t).toLowerCase()}.`,`Based on ${up.t.c.length} comparable sessions.`,act('#p-'+up.k,'See '+exName(up.k))]);
 if(!out.length)out.push(['Nothing to change: keep going as you are.','Based on the last 2 weeks of workouts.','']);
 return out.slice(0,3)}
function reviewH(){const due=revDue();if(!due){const f=revFirst(),h=revWk();return`<div class="sh">Your training review</div><div class="grp"><div class="r"><span class="m"><span class="s" style="margin:0">${f?'Your first review comes on '+esc(fmtDay(f))+'.':'Your first review comes after 2 weeks and 6 workouts'+(h.length?' ('+Math.max(0,6-h.length)+' more to go).':'.')}</span></span></div></div>`}
 return`<div class="sh">Your training review</div><div class="grp rev" id="review">${revFindings().map(([a,b,c])=>`<div class="r"><span class="m"><span class="t">${esc(a)}</span><span class="s">${esc(b)}</span>${c?`<span class="ra">${c}</span>`:''}</span></div>`).join('')}</div><p class="note" style="margin:8px 16px 0">Made on this phone from your logged workouts. The next one is on ${esc(fmtDay(addD(due,14)))}.</p>`}
/* the review as a reminder call to action on Workouts (DESIGN.md 4ab.2): × hides it until the next review */
function reviewCard(){const due=revDue();if(!due||state.revX===due||stage()<2)return'';const n=revFindings().length;return ctaH('remind','review','data-revgo','Your training review',n+' thing'+(n===1?'':'s')+' from the last 2 weeks',['data-revx="'+due+'"','Hide until the next review'])}
function vProg(){if(stage()<2){const n=nWk(),w=state.hist.filter(e=>S[e.s]&&!String(e.s).startsWith('cd-')&&e.d>=wkStart(ymd())).length;return{h:`<h1 class="lt">Progress</h1><div class="tiles"><div class="tile"><b>${n}</b><span>Workouts</span></div><div class="tile"><b>${w}</b><span>This week</span></div></div><div class="tip1 unl" role="note"><p>Charts of your weights, your weeks and your body records appear here after your 3rd workout. ${n?(3-n)+' more to go.':'Start with today\'s workout on the Workouts tab.'}</p></div>`}}
const from=rangeStart(),es=state.hist.filter(e=>e.d>=from),wo=es.filter(e=>catOf(e)!=='Mobility and stretching'||!String(e.s).startsWith('cd-'));
 const days=Math.max(1,dayDiff(from,ymd())+1),act=new Set(wo.map(e=>e.d)).size;
 let h='<h1 class="lt">Progress</h1>'+rangeCtl();
 const byDay=days<=28,wkNow=wo.filter(e=>e.d>=wkStart(ymd())).length;
 /* tiles say what they count: the period, this week against the plan, and days with a workout (DESIGN.md 4q) */
 const tgt=goalOn()?target():0;
 h+=`<p class="note" style="margin:10px 16px 12px">Since ${esc(fmtDay(from))}. This week counts from Monday.</p><div class="tiles"><div class="tile"><b>${wo.length}</b><span>Workouts</span></div><div class="tile"><b>${tgt?Math.min(wkNow,99)+' of '+tgt:wkNow}</b><span>${tgt?'This week’s plan':'This week'}</span></div><div class="tile"><b>${act}</b><span>Days you trained</span></div></div>`;
 h+=reviewH();
 h+=`<div class="sh">${byDay?'Workouts per day':'Workouts per week'}</div><div class="grp chart">${weekBars(wo,from,byDay)}<p class="tip" aria-live="polite">Tap a bar for details.</p></div>`;
 const cats=['Strength','Core and functional','Cardio','Mobility and stretching'],cc=cats.map(c=>wo.filter(e=>catOf(e)===c).length),mc=Math.max(1,...cc);
 {const C=musCounts(wo),miss=Object.keys(MUSCLES).filter(m=>!C.c[m]);if(Object.keys(C.c).length)h+=`<div class="sh">Muscles worked</div><div class="grp chart">${musMap(C,from,'Muscles worked since '+fmtDay(from)+', most first: '+musTxtList(C))}<p class="tip" aria-live="polite">Darker is more hard sets. Tap a muscle for details.${miss.length?' Not worked: '+esc(miss.map(m=>MUSCLES[m]).join(', ').toLowerCase())+'.':''}</p></div>`}
 h+=`<div class="sh">Workouts by type</div><div class="grp">${cats.map((c,i)=>`<div class="r mix"><span class="m">${c}</span><span class="mb"><i style="width:${Math.round(100*cc[i]/mc)}%"></i></span><span class="v">${cc[i]}</span></div>`).join('')}</div>`;
 const ks=[...new Set(es.filter(e=>e.w).flatMap(e=>Object.keys(e.w).filter(k=>e.w[k]>0)))];
 const rows=ks.map(k=>{const p=trendOf(k,from);return{k,p,last:p[p.length-1]}}).filter(x=>x.p.length).sort((a,b)=>b.last.e.ts-a.last.e.ts);
 const allEx=progAll||rows.length<=8,shown=allEx?rows:rows.slice(0,6);h+=`<div class="sh">Exercises</div>`+(rows.length?`<div class="grp">${shown.map(({k,p,last})=>{const t=trendCh(p);return`<a class="r go" href="#p-${esc(k)}"><span class="m"><span class="t">${esc(exName(k))}</span><span class="s">${show(last.v)} ${state.unit}${wmOf(k)==='each'?' per hand':''} · ${p.length<2?esc(fmtDay(last.e.d)):trendTxt(t,1)}</span></span>${spark(t?t.c.map(x=>({e:x.e,v:x[t.by]})):[])}</a>`}).join('')}${rows.length<=8?'':progAll?`<button class="r act" type="button" data-progall="0"><span class="m">Show fewer exercises</span></button>`:`<button class="r act" type="button" data-progall><span class="m">Show all exercises</span><span class="v">${rows.length}</span></button>`}</div>`:'<div class="grp"><div class="r"><span class="s" style="margin:0">No weights logged in this period.</span></div></div>');
 {/* cardio distance and pace (DESIGN.md 4aa.12): pace from the logged time when the time is in minutes */
  const cs=[...new Set(es.filter(e=>e.dist).flatMap(e=>Object.keys(e.dist)))].map(k=>{const p=es.filter(e=>e.dist&&e.dist[k]>0).sort((a,b)=>a.ts-b.ts).map(e=>{const rx=String((e.rx&&e.rx[k])||((pgItem(e,k)||{}).rx)||''),m=rx.match(/(\d+(?:\.\d+)?)\s*min/);return{e,v:e.dist[k],min:m?+m[1]:0}});return{k,p,last:p[p.length-1]}}).filter(x=>x.p.length).sort((a,b)=>b.last.e.ts-a.last.e.ts);
  if(cs.length)h+=`<div class="sh">Cardio distance</div><div class="grp">${cs.map(({k,p,last})=>{const d=+showD(last.v),pace=last.min&&d?last.min/d:0,pm=pace?Math.floor(pace)+':'+String(Math.round((pace%1)*60)).padStart(2,'0'):'';return`<div class="r"><span class="m"><span class="t">${esc(exName(k))}</span><span class="s">${esc(showD(last.v))} ${dUnit()}${pm?' · '+pm+' per '+dUnit():''} · ${esc(fmtDay(last.e.d))}</span></span>${p.length>1?spark(p):''}</div>`}).join('')}</div>`}
 if(sorePeriods().length){const n=sorePeriods().length;h+=`<div class="sh"></div><div class="grp"><a class="r go" href="#sore"><span class="m"><span class="t">Soreness</span></span><span class="v">${n}</span></a></div>`}
 return{h}}
function vProgEx(k){const r=vProgEx0(k);if(!progOn())return r;const u=state.unit,from=rangeStart(),pts=e1Series(k,from),pr=(li=>pgFor(k,li.rx,li.ssh))(pgLastItem(k)),has=(pgIndex()[k]||[]).length;let x='';
 if(pts.length>1)x+=`<div class="sh">Estimated 1RM</div><div class="grp chart">${lineChart(pts,u)}<p class="tip" aria-live="polite">From your best set of 12 reps or fewer.</p></div>`;
 if(has)x+=`<div class="sh">Progression</div><div class="grp">${pr.stalls>0?'<div class="r"><span class="m"><span class="t">Stalled recently</span><span class="s">The weight was lowered. Targets build up again from here.</span></span></div>':''}<button class="r act" type="button" data-pgreset="${k}"><span class="m">Restart progression for this exercise</span></button></div><p class="note">Clears targets and stall marks. Your history stays.</p>`;
 r.h+=x;return r}
let exKind={k:null,g:''};
function vProgEx0(k){if(exKind.k!==k)exKind={k,g:''};const kinds=[...new Set(trendOf(k).map(p=>p.g).filter(g=>KINDN[g]))],g=kinds.includes(exKind.g)?exKind.g:'';
 const from=rangeStart(),p=trendOf(k,from,g),all=trendOf(k,null,g),u=state.unit,nx=nextFor(k),t=trendCh(p);
 const rsT=x=>x.rs&&x.rs.some(([,w])=>w>0)?x.rs.map(([r,w])=>w>0?show(w)+' × '+r:r+' reps').join(' / '):x.sets?x.sets.map(v=>v>0?show(v):'–').join(' / '):show(x.v);
 p.forEach(x=>{x.tip=`${shortD(x.e.d)} · ${sName(x.e.s)}: ${rsT(x)} ${u}${x.light?'. A lighter session, left out of the change.':''}`});
 let h=`<div class="ey">${esc(exInfo(k)[1]||'Exercise')}</div><h1 class="lt">${esc(exName(k))}</h1><p class="sub">Top weight each session${wmOf(k)==='each'?', per hand':''}. Faint points are lighter sessions.</p>`+rangeCtl();
 if(kinds.length>1)h+=`<div class="chips" id="exgc" style="margin-top:12px">${chipsH('data-exg',['All'].concat(kinds.map(x=>KINDN[x])),g?KINDN[g]:'All')}</div>`;
 if(nx)h+=`<div class="sh">Next session</div><div class="grp"><div class="r"><span class="m"><span class="t">${esc(rxL(nx.rx))} at ${esc(nxW(nx))}${nx.kind==='up'?' ↑':''}</span><span class="s">${esc(nx.why)}</span></span></div></div>`;
 if(!all.length)return{h:h+'<div class="sh"></div><div class="grp"><div class="r"><span class="s" style="margin:0">No weights logged yet.</span></div></div>'};
 const best=Math.max(...all.map(x=>x.v)),last=all[all.length-1];
 h+=`<div class="tiles"><div class="tile"><b>${show(last.v)}</b><span>Latest ${u}</span></div><div class="tile"><b>${show(best)}</b><span>Best ${u}</span></div><div class="tile"><b class="${t&&t.pct>0?'up':''}">${t?sgn(t.pct)+'%':'–'}</b><span>${t&&t.by==='v'?'Top weight':'Strength'}</span></div></div><p class="note" style="margin:8px 16px 0">${esc(trendTxt(t))}${t?', comparing your typical recent sessions with your typical early ones':''}.</p>`;
 h+=p.length?`<div class="sh">Over time</div><div class="grp chart">${lineChart(p,u)}<p class="tip" aria-live="polite">Tap a point for details. The best session is marked; faint points are lighter sessions.</p></div>`:'<div class="sh"></div><div class="grp"><div class="r"><span class="s" style="margin:0">Nothing logged in this period.</span></div></div>';
 h+=`<div class="sh">Sessions</div><div class="grp">${[...all].reverse().slice(0,30).map(x=>`<a class="r go" href="#h-${x.e.ts}"><span class="m"><span class="t">${esc(fmtDay(x.e.d))}</span><span class="s">${esc(sName(x.e.s))}</span></span><span class="v">${x.sets?x.sets.map(v=>v>0?show(v):'–').join(' / '):show(x.v)} ${u}</span></a>`).join('')}</div>`;
 return{h}}

