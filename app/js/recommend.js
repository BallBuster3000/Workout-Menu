/* Workout Menu: Recommendation: day type, soreness, period days and session ranking. */

/* ---------- recommendation ---------- */
const ROT={lower:['lower-squat','lower-dead','lower-glute'],upper:['upper-bench','upper-incline','upper-single']};
const SORE={neck:['Neck',{Shoulders:.6,Back:.5,Power:.4}],shoulder:['Shoulder',{Shoulders:1,Chest:.8,Back:.6,Arms:.4,Power:.6}],elbow:['Elbow',{Arms:1,Chest:.7,Back:.7,Shoulders:.6,Power:.6}],wrist:['Wrist',{Chest:.8,Arms:.7,Shoulders:.5,Power:.6,Core:.3}],back:['Lower back',{Glutes:.8,Power:.8,Legs:.6,Back:.5,Core:.3}],hip:['Hip',{Glutes:.7,Legs:.7,Cardio:.3}],knee:['Knee',{Legs:1,Power:.6,Cardio:.5,Glutes:.3}],ankle:['Ankle',{Cardio:.8,Legs:.6,Power:.6}]};
const SEV=['Mild','Moderate','Strong'];
/* more specific areas. A joint can be set per side. SPAR names the joint whose exercise strain it shares; the area weights are its own. */
const SPAR={},SORE0=Object.keys(SORE);
['shoulder','elbow','wrist','hip','knee','ankle'].forEach(k=>{for(const[d,n]of[['r','Right'],['l','Left']]){const z=k+'_'+d;SORE[z]=[n+' '+SORE[k][0].toLowerCase(),SORE[k][1]];SPAR[z]=k}});
[['upback','Upper back',{Back:.9,Shoulders:.5,Chest:.3,Power:.5}],['chest','Chest',{Chest:1,Shoulders:.5,Arms:.3,Power:.4}],['abs','Abdomen',{Core:1,Power:.5,Back:.2}],
 ['hand_r','Right hand',{Arms:.7,Chest:.5,Back:.5,Shoulders:.2,Power:.5},'wrist'],['hand_l','Left hand',{Arms:.7,Chest:.5,Back:.5,Shoulders:.2,Power:.5},'wrist'],
 ['groin','Groin',{Legs:.7,Glutes:.4,Power:.5,Cardio:.3},'hip'],['glute','Glute',{Glutes:1,Legs:.6,Power:.5,Back:.3},'hip'],['ham','Hamstring',{Legs:.9,Glutes:.6,Power:.6,Cardio:.4,Back:.2},'hip'],['quad','Quad',{Legs:1,Glutes:.4,Power:.6,Cardio:.4},'knee'],
 ['calf','Calf',{Legs:.7,Cardio:.6,Power:.6},'ankle'],['shin','Shin',{Cardio:.7,Legs:.5,Power:.6},'ankle'],['foot_r','Right foot',{Cardio:.8,Legs:.5,Power:.6},'ankle'],['foot_l','Left foot',{Cardio:.8,Legs:.5,Power:.6},'ankle']].forEach(([k,n,w,par])=>{SORE[k]=[n,w];if(par)SPAR[k]=par});
const SOREG=[['Head and neck',['neck']],['Back and chest',['upback','back','chest','abs']],['Shoulders and arms',['shoulder','shoulder_r','shoulder_l','elbow','elbow_r','elbow_l','wrist','wrist_r','wrist_l','hand_r','hand_l']],['Hips and legs',['hip','hip_r','hip_l','groin','glute','quad','ham','knee','knee_r','knee_l','calf','shin']],['Ankles and feet',['ankle','ankle_r','ankle_l','foot_r','foot_l']]];
function exOfEntry(e){if(!S[e.s])return[];const sk=e.skip||{};return applySw(itemsOf0(e.s,e.lvl!=null?e.lvl:!!e.simple),e.sw).flatMap(it=>it.ss?it.items:[it]).filter(x=>!sk[x[0]]).map(x=>x[0]).concat((e.x||[]).map(x=>x[0]))}
function beforeSore(p){const a=pday(p.start);a.setDate(a.getDate()-2);const from=ymd(a);return state.hist.filter(e=>e.d>=from&&e.d<=p.start&&S[e.s]).sort((x,y)=>x.ts-y.ts)}
/* soreness: one editable record per day, applying to that day only. If yesterday was sore and today has no record yet, yesterday's areas still apply today and Workouts asks how it feels (DESIGN.md §4d). */
function sdRec(ds){const r=(state.soreDays||{})[ds];return r?r.a:null}
function soreDay(ds){return sdRec(ds)||{}}
function soreAsk(){const t=ymd();if(sdRec(t))return null;const y=addD(t,-1),r=sdRec(y);return r&&Object.keys(r).some(k=>SORE[k])?{d:y,r}:null}
function soreEff(){const q=soreAsk();return q?q.r:soreDay(ymd())}
function soreNow(){return Object.keys(soreEff()).filter(k=>SORE[k])}
function soreSev(a){return soreEff()[a]||0}
function setSoreDay(ds,rec){state.soreDays=state.soreDays||{};state.soreDays[ds]={a:rec,u:Date.now()};persist()}
let SPC=null;
function sorePeriods(){const sd=state.soreDays||{},days=Object.keys(sd).sort();if(!days.length)return[];const t=ymd(),key=t+'|'+days.length+'|'+days.map(d=>sd[d].u||0).join(',')+'|'+JSON.stringify(sd).length;if(SPC&&SPC.k===key&&SPC.sd===sd)return SPC.v.map(x=>Object.assign({},x));const v=sorePeriods0(sd,days,t);SPC={k:key,sd,v};return v.map(x=>Object.assign({},x))}
function sorePeriods0(sd,days,t){const out=[],cur={};
 let prev=null;for(const d of days){if(d>t)break;if(prev&&addD(prev,1)!==d)for(const a of Object.keys(cur)){out.push(cur[a]);delete cur[a]}prev=d;const r=soreDay(d);for(const a of Object.keys(cur))if(!(a in r)){out.push(cur[a]);delete cur[a]}
  for(const a in r){if(!SORE[a])continue;if(cur[a]){cur[a].until=d;cur[a].sev=Math.max(cur[a].sev,r[a])}else cur[a]={id:a+'@'+d,area:a,start:d,until:d,sev:r[a]}}}
 for(const a in cur){if(cur[a].until===t)cur[a].open=true;out.push(cur[a])}return out.sort((x,y)=>y.start.localeCompare(x.start))}
function soreOn(ds){return sorePeriods().filter(p=>p.start<=ds&&ds<=p.until)}
function soreMig(){if(state.sdv)return 0;state.sdv=1;const gz=new Set(state.gone||[]),L=(state.soreLog||[]).filter(p=>!gz.has('sore:'+p.id)),sd=state.soreDays=state.soreDays||{};
 for(const p of L.sort((a,b)=>a.start.localeCompare(b.start))){const r=Object.assign({},(sd[p.start]||{a:{}}).a);r[p.area]=p.sev||0;sd[p.start]={a:r,u:1};if(p.end&&p.end>p.start){const e=Object.assign({},soreDay(p.end));delete e[p.area];sd[p.end]={a:e,u:1}}}
 const o=state.sore||{};for(const k in o)if(SORE[k]&&!soreDay(ymd())[k]&&dayDiff(o[k],ymd())<=6){const r=Object.assign({},(sd[o[k]]||{a:{}}).a);r[k]=r[k]||0;sd[o[k]]={a:r,u:1}}
 return 1}
function soreTxt(){return soreNow().map(k=>SORE[k][0].toLowerCase()).join(' and ')}
const J=(o,ks)=>ks.split(' ').forEach(k=>JS[k]=o),JS={};
J({elbow:.8,shoulder:.8,wrist:.6},'bench dbbench incline');J({elbow:.8,shoulder:.8,wrist:.9},'pushup decline diamond cgpush');J({elbow:.4,shoulder:.4,wrist:.5},'wallpush inclpush');J({elbow:.5,shoulder:.4,wrist:.4},'floorpress');J({elbow:.9,shoulder:1,wrist:.6},'dips');
J({shoulder:1,elbow:.7,wrist:.5,neck:.4},'ohpseat ohpstand pike kbpushpress halo');J({shoulder:.6,elbow:.6,wrist:.4},'landmine');J({shoulder:1,elbow:.7,wrist:.5,knee:.8,back:.5},'thruster kbthruster');J({shoulder:.9,elbow:.6,knee:.9,hip:.5},'lungepress');
J({elbow:.7,shoulder:.5,wrist:.3},'pullup pulldown cgpulldown sarow csrow kbrow');J({elbow:.9,shoulder:.5,wrist:.4},'chinup');J({elbow:.7,shoulder:.5,back:.7,wrist:.3},'row');J({elbow:.7,shoulder:.6,wrist:.9},'renegade');J({elbow:.3,shoulder:.5},'facepull revfly pullapart ytw supermanpull');
J({elbow:1,wrist:.6},'curl hammer inclcurl');J({elbow:1,shoulder:.4},'skull kickback');J({elbow:1,shoulder:.6},'ohtri');J({shoulder:.8,elbow:.3},'latraise');
J({knee:.9,back:.8,hip:.5},'squat');J({knee:.9,back:.6,hip:.5},'fsquat');J({knee:.8,back:.4,hip:.4},'goblet');J({knee:.5,hip:.3},'chairsq');J({knee:.8},'wallsit');
J({knee:1,hip:.5,ankle:.4},'bulgarian dblunge stepup lunge');J({knee:.8,hip:.7,ankle:.4},'latlunge');J({ankle:.7},'calf');
J({back:1,hip:.6,knee:.2},'deadlift rdl dbrdl');J({back:.7,hip:.6,ankle:.4},'slrdl');J({back:.3,hip:.2},'hinge');J({back:.9,hip:.7,shoulder:.3,elbow:.2},'swingkb kbamswing');J({back:.8,hip:.6,elbow:.4,wrist:.5,shoulder:.4},'kbclean');J({back:.7,hip:.6,shoulder:.6,elbow:.5},'kbhpull');J({back:.9,hip:.7,shoulder:.8,elbow:.6,knee:.6,wrist:.5},'kbcomplex');
J({hip:.6,back:.3,knee:.2},'hipthrust bridge bridge1');
J({shoulder:.4,elbow:.4,back:.3},'plank');J({shoulder:.6,elbow:.5},'sideplank sideplank2 plank1');J({shoulder:.2,elbow:.2},'kneeplank');J({hip:.7,knee:.5,shoulder:.5},'copen');J({back:.4},'hollow superman');J({back:.1},'deadbug birddog');J({back:.8,shoulder:.6,wrist:.4},'wheel');J({shoulder:.6,elbow:.4,wrist:.5,hip:.3},'kneeraise');J({back:.6},'twist');J({neck:.5,back:.3},'bicycle');J({wrist:.8,shoulder:.6},'taps climber');J({wrist:.9,shoulder:.6},'bear');J({back:.5,wrist:.5},'suitcase');J({wrist:.6,elbow:.3,shoulder:.3,back:.4},'carry');
J({shoulder:.6,back:.5,elbow:.3},'slam');J({back:.6,shoulder:.5},'rotthrow');J({knee:.6,ankle:.5},'sled');J({knee:1,ankle:1,hip:.4},'jumpsq boxjump broad bounds jumplunge sprint');J({knee:.8,ankle:.8,hip:.4},'run');J({knee:.8,ankle:.9},'shuffle');J({knee:.8,wrist:.8,shoulder:.6,ankle:.7},'burpee');
J({back:.5,knee:.4,elbow:.3},'rower');J({back:.4,knee:.3,elbow:.2},'rowsteady');J({knee:.3,ankle:.3},'walk brisk');J({knee:.15,ankle:.15},'gentlewalk march');J({shoulder:.7,neck:.4},'swim');J({knee:.2},'kick');J({knee:.4},'bike');J({knee:.3},'ellip');J({knee:.7,ankle:.5},'stairs');
J({shoulder:.5,wrist:.6,elbow:.3},'downdog');J({back:.5,wrist:.4,shoulder:.3},'cobra');J({knee:.5,hip:.4,ankle:.2},'warrior2 lowlunge');J({knee:.2,ankle:.3},'tree');J({back:.3,neck:.3},'hundred slstretch rollup');J({back:.4,neck:.3,shoulder:.2},'pswim');J({hip:.3,back:.2},'legcircle');
const PAT={};const PP=(p,ks)=>ks.split(' ').forEach(k=>PAT[k]=p);PP('pushh','bench dbbench incline pushup decline diamond cgpush wallpush inclpush floorpress dips');PP('pushv','ohpseat ohpstand pike kbpushpress halo landmine latraise');PP('pull','pullup pulldown cgpulldown sarow csrow kbrow chinup row renegade facepull revfly pullapart ytw supermanpull');PP('arms','curl hammer inclcurl skull kickback ohtri');PP('squat','squat fsquat goblet chairsq wallsit');PP('lunge','bulgarian dblunge stepup lunge latlunge');PP('hinge','deadlift rdl dbrdl slrdl hinge hipthrust bridge bridge1');PP('core','plank sideplank sideplank2 plank1 kneeplank copen hollow deadbug birddog wheel kneeraise twist bicycle taps suitcase superman');PP('power','swingkb kbamswing kbclean kbhpull slam rotthrow jumpsq boxjump broad bounds jumplunge thruster kbthruster lungepress');PP('cond','run rower sprint shuffle burpee climber bear sled carry walk brisk gentlewalk march swim kick bike ellip rowsteady stairs');
PP('squat','bwsquat legpress minisq');PP('pushh','chestpress');PP('pull','cablerow');PP('hinge','nordic');
const SEVF=[.75,1,1.25];
const IMPACT=new Set(['run','sprint','shuffle','burpee','jumpsq','boxjump','broadjump','stairs','kick','skip','jacks','lungepress','lunge','bulgarian','dblunge']);
function exLoad(k){const A=soreNow();if(!A.length)return 0;const a=(META[k]||[])[1],j=JS[k];return Math.max(0,...A.map(z=>{const y=SPAR[z]||z;return(j?(j[y]||0):(y==='knee'||y==='ankle')&&IMPACT.has(k)?1:SORE[z][1][a]||0)*SEVF[soreSev(z)]}))}
const sessEx=id=>S[id]?itemsOf(id).flatMap(it=>it.ss?it.items:[it]).map(x=>x[0]):[];
function sessLoad(id){if(!soreNow().length||!S[id])return 0;const xs=sessEx(id);return xs.length?xs.filter(k=>exLoad(k)>=.6).length/xs.length:0}
function recentAreas(r){const t=ymd(),y=(()=>{const x=new Date();x.setDate(x.getDate()-1);return ymd(x)})(),es=state.hist.filter(e=>S[e.s]&&(r.trainedToday?e.d===t:e.d===y||e.d===t)),c={};let n=0;
 for(const e of es)for(const k of exOfEntry(e)){const a=(META[k]||[])[1];if(!a||a==='Mobility'||a==='Cardio')continue;c[a]=(c[a]||0)+1;n++}const out=new Set();for(const a in c)if(c[a]>=2||c[a]/n>=.2)out.add(a);return out}
function overlap(id,RA){if(!RA.size)return 0;const xs=sessEx(id).filter(k=>{const a=(META[k]||[])[1];return a&&a!=='Mobility'&&a!=='Cardio'});return xs.length?xs.filter(k=>RA.has(META[k][1])).length/xs.length:0}
/* ---- day type: rest / rest suggested / easy / comeback / normal ---- */
const isEarly=()=>new Date().getHours()<9,isLate=()=>new Date().getHours()>=21;
function trainDays(){const o={};for(const e of state.hist)if(S[e.s]&&S[e.s].g!=='mobility'&&!String(e.s).startsWith('cd-'))(o[e.d]=o[e.d]||[]).push(e);return o}
const addD=(ds,n)=>{const x=pday(ds);x.setDate(x.getDate()+n);return ymd(x)};
/* a light entry: rated Easy, or not rated and done at the gentle level (1), or stretching (DESIGN.md 4ab.5) */
const lightE=e=>{const s=S[e.s];if(!s||s.g==='mobility'||String(e.s).startsWith('cd-'))return true;const lv=e.lvl!=null?e.lvl:(s.lv||2);return e.eff===0||(e.eff==null&&lv<=1)};
/* demanding days in a run of days (newest first): days with at least one entry that is not light */
const demIn=(run,h)=>run.filter(d=>h.some(e=>e.d===d&&!lightE(e))).length;
function dayInfo(tm){const T=trainDays(),target=tm?addD(ymd(),1):ymd();let streak=0,d=addD(target,-1);while(T[d]){streak++;d=addD(d,-1)}
 const days=Object.keys(T).filter(x=>x<target).sort(),last=days[days.length-1],off=last?dayDiff(last,target)-1:null;
 const hard=x=>(T[x]||[]).some(e=>e.eff===2||(e.eff==null&&(S[e.s].lv||2)>=3)),h3=[1,2,3].filter(n=>hard(addD(target,-n))).length;
 /* a light day (rated Easy, or not rated and the workout was at the gentle level) does not count toward rest (DESIGN.md 4ab.5) */
 const light=x=>(T[x]||[]).every(lightE);
 let dem=0;for(let i=1;i<=streak;i++)if(!light(addD(target,-i)))dem++;
 const A=soreNow(),strong=A.filter(a=>soreSev(a)===2),mod=A.filter(a=>soreSev(a)===1),nm=a=>a.map(k=>SORE[k][0].toLowerCase()).join(' and ');
 let kind='normal',why='';
 if(strong.length){kind='rest';why='Strong pain in your '+nm(strong)+'. Rest, or keep it to gentle movement.'}
 else if(dem>=6){kind='rest';why=streak+' days in a row. Take a full rest day.'}
 else if(dem===5){kind='restsug';why=streak+' days in a row. A rest day is the best choice.'}
 else if(streak>=5&&!state.noEase){kind='easy';why=streak+' days in a row, '+(dem?'only '+dem+' of them demanding':'all of them light')+'. A recovery day keeps you fresh.'}
 else if(mod.length>=2){kind='restsug';why='Your '+nm(mod)+' are both sore. Rest or recover today.'}
 else if(off!=null&&off>=7){kind='back';why=off+' days off. Start easier and about '+(off>=14?20:10)+'% lighter.'}
 else if(!state.noEase&&streak>=3&&h3>=2){kind='easy';why=streak+' days in a row, '+h3+' of them hard. An easier day helps you recover.'}
 else if(streak>=2&&hard(addD(target,-1))&&(T[addD(target,-1)]||[]).some(e=>e.eff===2)){kind='easy';why='Yesterday was hard. Keep today lighter.'}
 /* a period day trains as usual; it is gentle only on the day the person asks for it (DESIGN.md 4j: cycle phase barely changes strength) */
 if(kind==='normal'||kind==='back'||kind==='easy'){const pd=perDay(target);if(pd&&state.per.gentle===target){kind='period';why='Period day '+pd+'. You asked for a gentle day: light mobility, stretching and easy walks.'}}
 return{kind,why,streak,off,early:!tm&&isEarly(),late:!tm&&isLate()}}
/* period tracking (opt-in, women only): on period days suggestions are gentle */
const perOn=()=>state.sex==='f'&&!!(state.per&&state.per.on),perLen=()=>Math.min(10,Math.max(2,(state.per&&state.per.len)||5));
function perDay(ds){if(!perOn())return 0;for(const x of state.per.log||[])if(x.s<=ds&&ds<=(x.e||addD(x.s,perLen()-1)))return dayDiff(x.s,ds)+1;return 0}
function dayAllows(D,id){const s=S[id];if(!s)return false;const lv=s.lv||2,g=s.g;
 if(D.kind==='rest'||D.kind==='restsug'||D.kind==='period')return g==='mobility'||(lv<=1&&g==='cardio');
 if(D.kind==='easy')return lv<=1||g==='mobility';
 if(D.kind==='back')return lv<=2;
 if(D.late&&(lv>=3||g==='intervals'||g==='cond'))return false;
 return true}
const heavySpine=id=>sessEx(id).some(k=>JS[k]&&JS[k].back>=.8);
const FIT=new Map();function sessFit(id){if(FIT.has(id))return FIT.get(id);const f=sessFit0(id);FIT.set(id,f);return f}
function sessFit0(id){const xs=sessEx(id),bad=xs.filter(k=>exLoad(k)>=.6),sw=bad.filter(k=>bestSwap(k,xs,id));return{ok:bad.length===sw.length&&bad.length<=2,n:sw.length}}
function fitNote(id){if(!soreNow().length)return'';const f=sessFit(id);return f.n?' · '+f.n+' swap'+(f.n>1?'s':'')+' for your '+soreTxt():''}
function recommend(o){FIT.clear();const r=recommend0(),ag=!!(o&&o.again&&r.trainedToday);if(ag){r.again=true;r.trainedToday=false}const D=dayInfo(r.trainedToday);r.day=D;const RA=recentAreas(r);
 const doneT=new Set(ag?state.hist.filter(e=>e.d===ymd()).map(e=>e.s):[]);
 if(ag){const te=state.hist.filter(e=>e.d===ymd()&&S[e.s]),hardT=te.some(e=>e.eff===2||(e.eff==null&&(S[e.s].lv||2)>=3&&!['cardio','mobility'].includes(S[e.s].g))),cardT=te.length&&te.every(e=>['cardio','intervals','mobility'].includes(S[e.s].g));
  if(D.kind==='normal'&&hardT){D.kind='easy';D.why='You already trained hard today, so keep this one light.'}else if(D.kind==='normal'){D.why=cardT?'You did '+te.map(e=>sName(e.s)).join(' and ')+' earlier, so strength work fits well now.':(['','First','Second','Third','Fourth','Fifth'][te.length+1]||'Another')+' session today. It avoids what you already trained ('+[...new Set(te.map(e=>sName(e.s)))].join(', ')+').';D.ag=1}}
 const wasHid=hidden(r.main);const ok=id=>S[id]&&!hidden(id)&&!doneT.has(id)&&!(state.level==='new'&&newBlock(id))&&dayAllows(D,id)&&sessFit(id).ok&&overlap(id,RA)<.5,pool=[...(r.alt||[]),...(state.plan||[]),...Object.keys(S).filter(id=>!S[id].cw&&!id.startsWith('cd-')&&S[id].items&&S[id].items.length)].filter((v,i,a)=>a.indexOf(v)===i);
 const rh=state.hist.filter(e=>S[e.s]).slice(-10),avgLv=rh.length?rh.reduce((t,e)=>t+(S[e.s].lv||2),0)/rh.length:2,lvGap=id=>rec||D.kind==='easy'?0:Math.round(Math.abs((S[id].lv||2)-avgLv)),lastT=id=>(state.hist.filter(e=>e.s===id).sort((a,b)=>b.ts-a.ts)[0]||{ts:0}).ts,mob=id=>S[id].g==='mobility'?1:0,rec=D.kind==='rest'||D.kind==='restsug'||D.kind==='period';
 const good=pool.filter(ok).sort((a,b)=>(rec?mob(b)-mob(a):mob(a)-mob(b))||(D.early?heavySpine(a)-heavySpine(b):0)||sessFit(a).n-sessFit(b).n||lvGap(a)-lvGap(b)||lastT(a)-lastT(b));
 const mainOk=!(ag&&/in a row|easy day|easier/i.test(r.why))&&ok(r.main)&&!(D.early&&heavySpine(r.main)&&good.some(x=>!heavySpine(x)))&&!rec;
 if(!mainOk&&good.length){const why0=wasHid&&!rec?'Next best after '+sName(r.main)+', which you skipped.':ag&&D.ag?'Fits with what you did earlier today.':rec||D.kind==='easy'||D.kind==='back'?D.why:soreNow().length&&!sessFit(r.main).ok?'Easy on your sore '+soreTxt()+'.':D.early&&heavySpine(r.main)?'Early morning, so no heavy back-loading lifts first.':!dayAllows(D,r.main)&&D.late?'Late in the day, so nothing too intense.':'Works different areas from your last workout.';r.main=good[0];r.why=why0}
 if(ag&&D.ag&&r.why.startsWith('Next in your plan'))r.why='Next in your plan · '+(state.hist.some(e=>e.d===ymd()&&['cardio','intervals'].includes((S[e.s]||{}).g))?'pairs well with your cardio earlier':'different areas from earlier');
 r.why+=fitNote(r.main);
 r.alt=[...r.alt.filter(x=>x!==r.main&&ok(x)),...good.filter(x=>x!==r.main)].filter((v,i,a)=>a.indexOf(v)===i).slice(0,2);return r}
const newBlock=id=>!!S[id]&&(!!S[id].nonew||(S[id].lv||2)>=3||['full','db-full','bw-full'].includes(id));
function recommend0(){const h=[...state.hist].filter(e=>!String(e.s).startsWith('cd-')).sort((a,b)=>b.ts-a.ts),today=ymd();
 if(goalOn()){const g=goalPick(h,today);if(g)return g}
 if(state.plan&&state.plan.length){const P=state.plan.filter(id=>S[id]),last=id=>(h.find(x=>x.s===id)||{ts:0}).ts,ord=[...P].sort((a,b)=>last(a)-last(b)||P.indexOf(a)-P.indexOf(b)),trainedToday=!!h.length&&h[0].d===today;
  const days=[...new Set(h.map(e=>e.d))].sort().reverse();let streak=0;if(days.length&&dayDiff(days[0],today)<=1){let c=days[0];streak=1;for(let i=1;i<days.length;i++){if(dayDiff(days[i],c)===1){streak++;c=days[i]}else break}}const dem=demIn(days.slice(0,streak),h);
  let main=ord[0],le=h.find(x=>x.s===ord[0]),why=!h.length?'The first workout in your plan.':le?'Next in your plan. Last done '+dayLc(fmtDay(le.d))+', the longest ago.':'Next in your plan. You have not done it yet.';const easyOne=P.find(id=>S[id].g==='mobility');if(dem>=3&&easyOne&&!state.noEase){main=easyOne;why='You have trained '+streak+' days in a row, so take it easier.'}
  if(wkDone().length>=target()&&!/in a row/.test(why))why='This week\'s target is done, so this one is a bonus.';
  return{main,why,alt:ord.filter(x=>x!==main).slice(0,2),trainedToday,today:h.filter(e=>e.d===today)}}
 if(state.level==='new'){const R=['starter','walk-gentle','posture','quick10','balance','chair'],last=id=>(h.find(x=>x.s===id)||{ts:0}).ts,ord=[...R].sort((a,b)=>last(a)-last(b));const trainedToday=!!h.length&&h[0].d===today;
  return{main:ord[0],why:h.length?'Short and simple. Do what feels comfortable today.':'A short, gentle session to start. Stop whenever you need.',alt:[ord[1],ord[2]],trainedToday,today:h.filter(e=>e.d===today)}}
 if(!h.length)return{main:'full',why:'A simple full-body session to start. Suggestions get more specific as you log workouts.',alt:['easy','mobility'],trainedToday:false,today:[]};
 const days=[...new Set(h.map(e=>e.d))].sort().reverse();
 let streak=0;if(days.length&&dayDiff(days[0],today)<=1){let cur=days[0];streak=1;for(let i=1;i<days.length;i++){if(dayDiff(days[i],cur)===1){streak++;cur=days[i]}else break}}
 const dem=demIn(days.slice(0,streak),h);
 const trainedToday=days[0]===today;
 const since=g=>{const e=h.find(x=>S[x.s]&&(Array.isArray(g)?g.includes(S[x.s].g):S[x.s].g===g));return e?dayDiff(e.d,today):null};
 const due=[];const si=since('intervals'),sm=since('mobility');
 if(si==null||si>=7)due.push(['intervals','Soccer intervals: none in the last 7 days']);
 if(sm==null||sm>=7)due.push(['mobility','Mobility: none in the last 7 days']);
 const lastStr=h.find(x=>S[x.s]&&['lower','upper','full'].includes(S[x.s].g));
 let type;if(!lastStr)type='lower';else{const g=S[lastStr.s].g;if(g==='lower')type='upper';else if(g==='upper')type='lower';else{const sl=since('lower'),su=since('upper');type=(sl==null||(su!=null&&sl>=su))?'lower':'upper'}}
 const pick=ROT[type].map(id=>[id,(h.find(x=>x.s===id)||{ts:0}).ts]).sort((a,b)=>a[1]-b[1])[0][0];
 let main=pick,why;
 if(!lastStr)why='You have not logged a strength day yet.';else why='Last strength day was '+sName(lastStr.s)+', '+(x=>/^(Today|Yesterday)$/.test(x)?x.toLowerCase():x)(fmtDay(lastStr.d))+'.';
 let alt=[(si==null||si>=7)?'intervals':'easy',(sm==null||sm>=7)?'mobility':'core'];
 if(dem>=3&&!state.noEase){alt=['easy',main];main='mobility';why='You have trained '+streak+' days in a row, so take it easier.'}
 return{main,why,alt,trainedToday,today:h.filter(e=>e.d===today)}}

