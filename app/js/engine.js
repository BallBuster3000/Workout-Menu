/* Workout Menu: Progression engine (pure functions; unit tested by tests/engine_test.js). */
/*ENGINE-START*/
/* ---------- progression engine ----------
   Pure rules. No DOM, no clock (today is passed in), no randomness, no state. Loads in and out are kg.
   pgPrescribe(ex, ctx) replays the logged exposures of one exercise and returns what to do next.
   ex:  {rx0, sets0, cls, eq, upper, cap, harder, harderN}
        cls: main comp iso bw hold power cx steady intv mob. eq: bar db kb stack or ''.
   ctx: {today, unit, mode, goal, steps, small, holdWhy, hist}
        hist: exposures, oldest first: {d, sets:[[n, kg]...], mode, nc}. An entry without sets has ap:true and loads:[kg...]: done as prescribed. nc means not comparable
        (another level, swapped in, sore, deload). steps: smallest jumps, in the display unit.
   Returns {rx, sets, n, load, mode, mark, decision, reason, variant, stalls, base, first}. */
const PG_KG=2.2046226;
const pgDay=d=>Date.parse(d+'T12:00:00Z')/864e5;
const pgGap=(a,b)=>Math.round(pgDay(b)-pgDay(a));
const pgNum=v=>String(Math.round(v*100)/100);
const pgLoaded=ex=>['main','comp','iso','power','cx'].includes(ex.cls);
/* sets and rounds are capped at 30, as setCnt does: a typed "99999999999x" would otherwise make a list too long to exist, and the workout could not be saved */
const pgSetCap=v=>Math.min(30,+v);
function pgParse(rx){rx=String(rx==null?'':rx).trim();
 let m=rx.match(/^(\d+)\s*x\s*$/i);if(m)return{kind:'rounds',pre:m[1]+'x',sets:pgSetCap(m[1]),n:0,unit:'',suf:'',max:false};
 m=rx.match(/^((\d+)\s*x\s*)?(\d+|max)((?:\s*(?:sec|min|s|m))(?![a-z]))?(.*)$/i);if(!m)return null;
 const u=(m[4]||'').trim().toLowerCase(),max=/max/i.test(m[3]);
 return{kind:u==='sec'||u==='s'?'secs':u==='min'?'mins':u==='m'?'dist':'reps',pre:m[1]||'',sets:m[2]?pgSetCap(m[2]):null,n:max?0:+m[3],unit:m[4]||'',suf:m[5]||'',max}}
function pgFmt(p,sets,n){if(p.kind==='rounds')return sets+'x';const pre=p.pre?p.pre.replace(/^\d+/,sets):'';return(p.max&&n?pre.trim():pre)+(p.max&&!n?'max':n)+p.unit+p.suf}
function pgRange(ex,goal,br){const m=goal==='muscle'||goal==='lean',c=ex.cls;let r;
 if(c==='main')r=m?[6,10]:[8,12];else if(c==='comp')r=[8,12];else if(c==='iso')r=m?[10,15]:[12,15];
 else if(c==='power')r=[3,5];else if(c==='cx')r=[5,7];else r=[8,12];
 return br?[r[0]+2*br,r[1]+2*br]:r}
function pgStepOf(ex,ctx,stalled){const s=ctx.steps||{};let v=ex.eq==='bar'?(ex.upper?s.barUp:s.barLo):ex.eq==='db'?s.db:ex.eq==='kb'?s.kb:s.stack;
 if(ex.eq==='bar'&&stalled&&ctx.small)v=v/2;if((ex.eq==='db'||ex.eq==='kb')&&ctx.mode==='total')v*=2;return v||1}
const pgFloor=(v,st)=>Math.max(st,Math.floor(v/st+1e-9)*st);
/* the lighter weight for a reset, a gap or an easy week: the step below the target, but never more than about 20% under the old weight, so a light weight on a big step is not cut in half */
const pgDn=(v,st)=>{let a=pgFloor(v,st);if(a<v*.89){const h=st/2;a=Math.max(h,Math.floor(v/h+1e-9)*h)}return a};
const pgConv=(kg,from,to)=>from===to||kg==null?kg:to==='each'?kg/2:kg*2;
const pgR2=v=>Math.round(v*100)/100;
/* heaviest load of an exposure, in kg, in the current mode (null when no load was logged) */
function pgTop(sets,mode,ctx){const t=Math.max(0,...sets.map(s=>pgConv(s[1]||0,mode||ctx.mode,ctx.mode)));return t>0?t:null}

/* the first prescription, with no history */
function pgInit(ex,p,ctx){const r=pgRange(ex,ctx.goal,0);let n=p.n;
 if(pgLoaded(ex)&&p.kind==='reps'&&n>0)n=Math.min(r[1],Math.max(r[0],n));
 return{sets:ex.sets0||p.sets||1,n,load:null,decision:'first',reason:''}}

/* one step up from what was achieved (st.base) */
function pgStep(st,ex,p,ctx){const b=st.base,r=pgRange(ex,ctx.goal,st.br),f=ctx.unit==='lb'?PG_KG:1,c=ex.cls,t=Object.assign({},b,{decision:'hold',reason:'Same as last time.',variant:null});
 if(c==='steady'){const old=st.log.filter(x=>pgGap(x.d,ctx.today)>=7).pop();
  if(old){const n=Math.max(b.n,Math.min(Math.floor(old.n*1.1+1e-9),Math.floor(b.n*1.1+1e-9)));if(n>b.n){t.n=n;t.decision='reps';t.reason='Up '+(n-b.n)+' min: no more than 10% a week.'}}
  return t}
 if(c==='intv'){const cap=ex.cap||12;if(b.sets<cap){t.sets=b.sets+1;t.decision='reps';t.reason='One more round: all '+b.sets+' done last time.'}return t}
 if(c==='bw'||c==='hold'){const cap=ex.cap||(c==='hold'?60:ctx.goal==='muscle'||ctx.goal==='lean'?15:20);
  if(p.max){t.n=b.n+1;t.decision='reps';t.reason='Up 1 rep: beat '+b.n+' last time.';return t}
  const inc=c==='hold'?5:1;
  if(b.n<cap){t.n=Math.min(cap,b.n+inc);t.decision='reps';t.reason=c==='hold'?'Up '+inc+' seconds: all sets done last time.':'Up 1 rep: all '+b.sets+' sets done last time.';return t}
  st.capHits++;
  if(st.capHits>=2&&ex.harder){t.variant=ex.harder;t.variantN=ex.harderN||r[0];t.decision='variant';t.reason='Ready for a harder version: the top target was done twice.'}
  else t.reason='Same as last time: at the top target.';
  return t}
 if(b.n<r[1]){t.n=b.n+1;t.decision='reps';t.reason='Up 1 rep: all '+b.sets+' sets of '+b.n+' done last time.';return t}
 if(b.load==null)return t;
 if(c==='power'&&st.capHits<1){st.capHits++;t.reason='Same as last time: reps stay low, quality first.';return t}

 const step=pgStepOf(ex,ctx,st.stalls.length>0);
 if(step/(b.load*f)>.15&&b.n<Math.min(r[1]+3,20)&&ex.cls!=='power'){t.n=b.n+1;t.decision='reps';t.reason='Up 1 rep: the next weight is a big jump, so add reps first.';return t}
 const nl=pgR2((Math.floor(b.load*f/step+1e-6)*step+step)/f);
 t.load=nl;t.n=r[0];t.decision='up';st.capHits=0;
 t.reason='Up '+pgNum(step)+' '+ctx.unit+': all '+b.sets+' sets of '+b.n+' done last time.';return t}

/* weeks off */
function pgGapAdj(t0,gap,ex,p,ctx,st){if(gap<15||t0.decision==='none')return t0;
 const t=Object.assign({},t0,{load:st.base.load,n:st.base.n,sets:st.base.sets}),f=ctx.unit==='lb'?PG_KG:1,heavy=gap>28,k=heavy?.8:.9,u=Object.assign({},t,{variant:null});
 if(t.load!=null){u.load=pgR2(pgDn(t.load*f*k,pgStepOf(ex,ctx,false))/f);if(heavy)u.n=Math.min(pgRange(ex,ctx.goal,st.br)[0],t.n)}
 else if(!p.max)u.n=Math.max(1,Math.floor(t.n*k));
 u.decision='gap';u.reason='Lighter: '+Math.round(gap/7)+' weeks since you last did this.';return u}

function pgReplay(ex,p,ctx){const st={br:0,capHits:0,miss:0,stalls:[],log:[],last:null};
 st.next=pgInit(ex,p,ctx);st.base=Object.assign({},st.next);
 for(const e of ctx.hist){if(e.nc)continue;
  const rec=Object.assign({},ctx,{today:e.d}),P=st.last?pgGapAdj(st.next,pgGap(st.last,e.d),ex,p,rec,st):st.next;
  let sets=e.ap?Array.from({length:P.sets||1},(_,i)=>[P.n||(p.kind==='rounds'?1:0),(e.loads||[])[i]||(e.loads||[]).slice(-1)[0]||0]):(e.sets||[]);sets=sets.filter(s=>s[0]>0);if(!sets.length)continue;
  const top=pgTop(sets,e.mode,ctx),f=ctx.unit==='lb'?PG_KG:1,range=pgRange(ex,ctx.goal,st.br);
  const working=top!=null?sets.filter(s=>pgConv(s[1]||0,e.mode||ctx.mode,ctx.mode)>=top*.999):sets;
  const r=Math.min(...working.map(s=>s[0])),tr=P.n,clamp=v=>pgLoaded(ex)?Math.min(range[1],Math.max(range[0],v)):v;
  st.log.push({d:e.d,n:ex.cls==='intv'?sets.length:r});
  if(ex.cls==='intv'){ /* rounds are the variable: reps and rest are as written */
   const met=sets.length>=P.sets;st.base=Object.assign({},P,{sets:Math.min(P.sets,sets.length)||1});
   st.next=met?pgStep(st,ex,p,rec):Object.assign({},st.base,{decision:'hold',reason:'Same as last time.'});st.last=e.d;continue}
  const lc=P.load!=null&&top!=null?(top>P.load*1.02?'more':top<P.load*.98?'less':'same'):'same',met=p.max||r>=tr;
  if(lc!=='same'||P.load==null&&top!=null){ /* the user logged their own weight: that is the baseline */
   st.base={sets:P.sets,n:clamp(r),load:top};st.miss=0;
   st.next=r>=tr?pgStep(st,ex,p,rec):Object.assign({},st.base,{decision:'baseline',reason:lc==='more'||P.load==null?'Starting from the weight you logged.':''})}
  else if(met){st.base={sets:P.sets,n:r,load:P.load};st.miss=0;st.next=pgStep(st,ex,p,rec)}
  else{
   const short=sets.reduce((a,s)=>a+Math.max(0,tr-s[0]),0),big=short/(tr*sets.length)>.2;st.miss++;
   if(big||st.miss>=2){
    const sf=pgStepOf(ex,ctx,true),nl=P.load!=null?pgR2(pgDn(P.load*f*.9,sf)/f):null;let nn=P.load!=null?range[0]:Math.max(1,Math.round(tr*.9));
    st.stalls.push(e.d);st.stalls=st.stalls.filter(d=>pgGap(d,e.d)<=56);st.miss=0;
    const why=(big?'well short last time. ':'two sessions short. ')+'Build up again from here.',lead=nl!=null?'Back to '+pgNum(pgR2(nl*f))+' '+ctx.unit+': ':'Lower target: ';
    if(st.stalls.length>=3&&st.br<1){st.br=1;st.stalls=[];nn=pgRange(ex,ctx.goal,1)[0];st.next={sets:P.sets,n:nn,load:nl,decision:'stimulus',reason:'Three stalls in eight weeks. Lighter weight with more reps for a while.'}}
    else st.next={sets:P.sets,n:nn,load:nl,decision:'reset',reason:lead+why};
    st.base=Object.assign({},st.next)}
   else{st.base={sets:P.sets,n:tr,load:P.load};st.next=Object.assign({},st.base,{decision:'repeat',reason:'Same as last time: a few reps short.'})}}
  st.last=e.d}
 return st}

/* deload week: fewer sets, lighter, shorter holds, easier cardio. It never records a progression decision. */
function pgDeloadAdj(t,ex,p,ctx){const f=ctx.unit==='lb'?PG_KG:1,u=Object.assign({},t,{decision:'deload',reason:'Easy week: lighter so you recover.',variant:null});
 if(ex.cls==='intv')u.sets=Math.max(1,Math.round(t.sets*.6));
 else if(p.sets!=null&&p.kind!=='rounds'&&ex.cls!=='steady')u.sets=Math.max(Math.min(ex.cls==='main'||ex.cls==='comp'?2:1,t.sets),Math.round(t.sets*.6));
 if(t.load!=null)u.load=pgR2(pgDn(t.load*f*.9,pgStepOf(ex,ctx,false))/f);
 if(ex.cls==='hold')u.n=Math.max(5,Math.round(t.n*.75/5)*5);
 if(ex.cls==='steady')u.n=Math.max(1,Math.round(t.n*.8));
 return u}
function pgPrescribe(ex,ctx){const p=pgParse(ex.rx0);
 if(!p||ex.cls==='mob'||ex.cls==='steady'&&p.kind!=='mins')return{rx:ex.rx0,sets:ex.sets0||1,n:0,load:null,mode:ctx.mode,mark:'same',decision:'none',reason:'',variant:null,stalls:0,base:null,first:true};
 const st=pgReplay(ex,p,ctx),has=!!st.last;let t=st.next;
 if(has){t=pgGapAdj(st.next,pgGap(st.last,ctx.today),ex,p,ctx,st);if(ex.cls==='steady'&&t.decision!=='gap')t=pgStep(st,ex,p,ctx)}
 if(ctx.holdWhy&&t.decision!=='gap')t=Object.assign({},has?st.base:t,{decision:'hold',reason:'Held: '+ctx.holdWhy,variant:null});
 if(ctx.deload&&ex.cls!=='mob')t=pgDeloadAdj(has?st.base:t,ex,p,ctx);
 const b=st.base;let mark='same';
 if(has&&b){if(t.load!=null&&b.load!=null&&t.load>b.load+.001||t.n>b.n||t.sets>b.sets)mark='up';else if(t.load!=null&&b.load!=null&&t.load<b.load-.001||t.n<b.n)mark='down'}
 return{rx:pgFmt(p,p.sets!=null||p.kind==='rounds'?t.sets:null,t.n),sets:t.sets,n:t.n,load:t.load,mode:ctx.mode,mark,decision:t.decision,reason:t.reason,variant:t.variant||null,variantN:t.variantN||null,stalls:st.stalls.length,base:b,first:!has,lastD:st.last,stallD:st.stalls.length?st.stalls[st.stalls.length-1]:null}}

/* ---------- weeks, blocks and volume ---------- */
const pgAdd=(d,k)=>new Date(pgDay(d)*864e5+k*864e5).toISOString().slice(0,10);
const pgMon=d=>pgAdd(d,-((new Date(pgDay(d)*864e5).getUTCDay()+6)%7));
/* q: Mondays of weeks with 2 or more strength sessions, sorted. Returns the place in the block: week 1..len are building, the next is the easy week. A gap of 3 weeks or more starts a new block. */
function pgBlock(q,today,len,from){if(!len)return null;const mon=pgMon(today),past=q.filter(m=>m<mon&&(!from||m>=from));let n=0;
 if(past.length){let i=past.length-1;if(pgGap(past[i],mon)<=21){n=1;while(i>0&&pgGap(past[i-1],past[i])<=21){n++;i--}}}
 const L=len+1,w=n%L+1;return{week:w,of:len,deload:w===L,n}}
/* an easy week is offered early when 2 or more lifts stalled together, or soreness was logged on 3 of the last 7 days */
function pgEarly(stalled,soreDays){return stalled>=2?'Two or more lifts have stalled.':soreDays>=3?'You logged soreness on '+soreDays+' of the last 7 days.':''}
const pgVolBand=g=>g==='muscle'||g==='lean'?[10,20]:g==='health'?[4,10]:[6,12];
/* v1, v2: hard sets per area in the last 7 days and the 7 days before. Low: below the minimum two weeks running. High: above the maximum this week. */
function pgVolState(v1,v2,band,areas){return{low:areas.filter(a=>(v1[a]||0)<band[0]&&(v2[a]||0)<band[0]),high:areas.filter(a=>(v1[a]||0)>band[1])}}
/* warm-up sets before the work sets of a loaded lift (DESIGN.md 4aa.7): a short ramp, never logged, never counted as hard
   sets and never used by progression. work and step are in the unit shown, bar is the empty bar (barbell only).
   Returns [[reps, load], ...], lightest first; none when the work weight is too light to ramp */
function pgWarm(work,ld,step,bar){if(!(work>0)||!(step>0))return[];const ramp=ld==='bar'?[[5,.4],[5,.6],[3,.8]]:ld==='pair'||ld==='one'?[[8,.5],[4,.75]]:ld==='stack'?[[8,.5]]:[];
 const out=[],R=v=>Math.round(v*100)/100;let prev=0;if(ld==='bar'&&work>bar*1.25){out.push([8,R(bar)]);prev=bar}
 for(const[r,f]of ramp){const v=Math.round(work*f/step)*step;if(v<=prev+1e-9||v>=work-1e-9||v<(ld==='bar'?bar:step))continue;out.push([r,R(v)]);prev=v}return out}
/*ENGINE-END*/
