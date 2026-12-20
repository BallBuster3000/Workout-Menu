/* Workout Menu: Sheets and overlays, library, builder and calendar. */
const WG={"kbrow":["kb-row",1.603,2],"wheel":["ab-wheel",2.357,1],"shoulderroll":["arm-circles",0.881,1],"pullapart":["band-pull-apart",1.811,2],"row":["barbell-row",2.054,2],"bear":["bear-crawl",1.453,1],"bench":["bench-press",1.921,2],"revfly":["bent-over-rear-delt-raise",2.255,2],"curl":["bicep-curl",1.006,2],"bicycle":["bicycle-crunch",2.594,1],"birddog":["bird-dog",2.116,1],"deepsq":["bodyweight-squat",1.202,2],"bulgarian":["bulgarian-split-squat",1.735,2],"burpee":["burpee",2.813,3],"catcow":["cat-cow-stretch",2.729,2],"csrow":["chest-supported-row",1.858,2],"latst":["childs-pose",3.094,2],"chinup":["chin-up",1.364,2],"cgpulldown":["close-grip-lat-pulldown",0.934,2],"copen":["copenhagen-plank",2.11,1],"xshoulder":["cross-body-shoulder-stretch",0.465,1],"bike":["cycling",0.676,1],"deadbug":["dead-bug",3.88,2],"decline":["decline-push-up",3.272,2],"cgpush":["diamond-push-up",3.01,2],"diamond":["diamond-push-up",3.01,2],"chestst":["doorway-chest-stretch",0.489,1],"dbbench":["dumbbell-bench-press",1.657,2],"floorpress":["dumbbell-bench-press",1.657,2],"ohtri":["dumbbell-overhead-tricep-extension",1.288,2],"dbrdl":["dumbbell-romanian-deadlift",1.121,2],"skull":["dumbbell-skull-crusher",2.288,2],"ellip":["elliptical",0.589,1],"facepull":["face-pull",1.804,2],"carry":["farmer-carry",0.491,1],"suitcase":["farmer-carry",0.491,1],"fsquat":["front-squat",1.686,2],"bridge":["glute-bridge",4.087,2],"goblet":["goblet-squat",1.178,2],"hammer":["hammer-curl",1.006,2],"hamfloss":["hamstring-stretch",0.788,1],"hamst":["hamstring-stretch",0.788,1],"kneeraise":["hanging-knee-raise",1.664,2],"march":["high-knees",0.461,1],"hipthrust":["hip-thrust",2.763,2],"hollow":["hollow-body-hold",2.098,1],"inclcurl":["incline-dumbbell-curl",1.48,2],"incline":["incline-dumbbell-press",1.549,2],"inclpush":["incline-push-up",2.67,2],"jumpsq":["jump-squat",1.081,2],"swing":["kettlebell-swing",1.115,2],"swingkb":["kb-swing",1.603,2],"couch":["kneeling-hip-flexor-stretch",0.975,1],"hipflex":["kneeling-hip-flexor-stretch",0.975,1],"landmine":["landmine-press",2.256,2],"pulldown":["lat-pulldown",0.91,2],"latlunge":["lateral-lunge",2.045,2],"latraise":["lateral-raise",1.695,2],"shuffle":["lateral-shuffle",0.825,1],"legswing":["leg-swings-stretch",1.764,2],"climber":["mountain-climber",2.923,2],"sarow":["one-arm-dumbbell-row",1.99,2],"pike":["pike-push-up",2.516,2],"plank":["plank",2.256,1],"plank1":["plank",2.256,1],"taps":["plank-shoulder-tap",2.149,2],"ytw":["prone-y-raise",2.462,2],"pullup":["pull-up",1.405,2],"thruster":["push-press",1.609,2],"pushup":["push-up",3.502,2],"lunge":["reverse-lunge",1.356,2],"rdl":["romanian-deadlift",1.452,2],"rowsteady":["rowing",2.377,2],"rower":["rowing",2.377,2],"run":["running",0.85,1],"sprint":["running",0.85,1],"twist":["russian-twist",2.81,2],"ohpseat":["seated-dumbbell-press",1.466,2],"sideplank":["side-plank",2.059,1],"sideplank2":["side-plank",2.059,1],"bridge1":["single-leg-glute-bridge",3.055,2],"slrdl":["single-leg-romanian-deadlift",1.936,2],"bounds":["skater-hop",1.308,2],"squat":["squat",1.81,2],"stairs":["stair-climber",0.579,1],"ohpstand":["standing-dumbbell-press",1.108,2],"quadst":["standing-quad-stretch",0.458,1],"stepup":["step-up",1.276,2],"supermanpull":["superman",2.982,1],"superman":["superman-hold",2.852,1],"deadlift":["trap-bar-deadlift",1.984,2],"kickback":["tricep-kickback",1.866,2],"brisk":["walking",0.851,1],"walk":["walking",0.851,1],"dblunge":["walking-lunge",0.715,1],"jumplunge":["walking-lunge",0.715,1],"calfst":["wall-calf-stretch",0.904,1],"wallpush":["wall-push-up",1.473,2],"wallsit":["wall-sit",0.57,1],"wgs":["worlds-greatest-stretch",2.029,2],"kbclean":["kb-clean",1.603,2],"kbhpull":["kb-high-pull",1.603,2],"kbamswing":["kb-american-swing",1.603,2],"kbthruster":["kb-thruster",1.603,2],"kbpushpress":["kb-push-press",1.603,2],"fastwalk":["walking",0.851,1],"bwsquat":["bodyweight-squat",1.202,2],"minisq":["bodyweight-squat",1.202,2]};
/* ---------- overlay ---------- */
const ov=document.getElementById('ov'),panel=document.getElementById('panel');let lastFocus=null;
/* ---------- sheet drag: pull down to close, pull up to expand (DESIGN.md §4l) ---------- */
let sd=null;const dlgMode=()=>matchMedia('(min-width:700px) and (min-height:560px)').matches;
const sheetFull=on=>{panel.classList.toggle('full',on)};
panel.addEventListener('touchstart',ev=>{if(onbLock||dlgMode()||ov.hidden)return;if(ev.target.closest('input,textarea,select,.stepper,.chips,.choice,.sw'))return;const t=ev.touches[0],r=panel.getBoundingClientRect();
 sd={y:t.clientY,t:Date.now(),head:t.clientY-r.top<72||!!ev.target.closest('.grab,.ph'),dy:0,on:false}},{passive:true});
panel.addEventListener('touchmove',ev=>{if(!sd)return;const y=ev.touches[0].clientY,dy=y-sd.y;
 if(!sd.on){if(Math.abs(dy)<6)return;const down=dy>0,canGrow=panel.scrollHeight>panel.clientHeight+4&&!panel.classList.contains('full');
  if((down&&(sd.head||panel.scrollTop<=0))||(!down&&canGrow&&(sd.head||panel.scrollTop<=0))){sd.on=true;sd.y=y;sd.t=Date.now();panel.style.transition='none'}else{sd=null;return}}
 ev.preventDefault();const d=y-sd.y;sd.dy=d;const v=d>0?d:-Math.pow(-d,.75);panel.style.transform=`translateY(${v}px)`;if(d>0)ov.style.background=`rgba(0,0,0,${(.4*Math.max(0,1-d/panel.offsetHeight)).toFixed(3)})`},{passive:false});
const sdEnd=()=>{if(!sd)return;const s=sd;sd=null;if(!s.on)return;const vel=s.dy/Math.max(1,Date.now()-s.t),full=panel.classList.contains('full');
 panel.style.transition='transform .3s cubic-bezier(.32,.72,0,1),max-height .3s cubic-bezier(.32,.72,0,1)';ov.style.transition='background .3s';
 if(s.dy>Math.min(160,panel.offsetHeight*.3)||(vel>.55&&s.dy>30)){panel.style.transform='translateY(110%)';ov.style.background='rgba(0,0,0,0)';setTimeout(()=>{userClose();panel.style.transform='';panel.style.transition='';ov.style.background='';ov.style.transition=''},280);return}
 if(s.dy<-40&&!full)sheetFull(true);else if(full&&s.dy>50)sheetFull(false);
 panel.style.transform='';ov.style.background='';setTimeout(()=>{panel.style.transition='';ov.style.transition=''},320)};
panel.addEventListener('touchend',sdEnd);
/* a touch that nothing inside the sheet can scroll never reaches the page behind it (DESIGN.md 4l) */
const canScr=(el,dx,dy)=>{for(let e=el;e&&e!==ov;e=e.parentElement){const cs=getComputedStyle(e);if(Math.abs(dy)>=Math.abs(dx)&&/(auto|scroll)/.test(cs.overflowY)&&e.scrollHeight>e.clientHeight+1&&(dy>0?e.scrollTop>0:e.scrollTop+e.clientHeight<e.scrollHeight-1))return true;if(Math.abs(dx)>Math.abs(dy)&&/(auto|scroll)/.test(cs.overflowX)&&e.scrollWidth>e.clientWidth+1)return true;if(e.tagName==='TEXTAREA'||e.tagName==='INPUT')return true}return false};
let ovT=null;ov.addEventListener('touchstart',ev=>{const t=ev.touches[0];ovT={x:t.clientX,y:t.clientY}},{passive:true});
ov.addEventListener('touchmove',ev=>{if(!ovT||ev.touches.length>1)return;const t=ev.touches[0],dx=t.clientX-ovT.x,dy=t.clientY-ovT.y;if(ev.cancelable&&!canScr(ev.target,dx,dy))ev.preventDefault()},{passive:false});panel.addEventListener('touchcancel',sdEnd);
panel.addEventListener('click',ev=>{if(ev.target.closest('.grab')&&panel.scrollHeight>panel.clientHeight+4)sheetFull(!panel.classList.contains('full'))});

let cid=0;function figure(k){const fr=POSE[EX[k]?EX[k][0]:'']||POSE.walk,n=fr.length,id='c'+(++cid);
 const g=fr.map((f,i)=>`<g transform="translate(${i*200} 0)" clip-path="url(#${id})">${draw(f)}</g>`).join('');
 return{svg:`<svg viewBox="0 -34 ${n*200} 214" role="img" aria-label="${n>1?'Start and finish position':'Position'}"><defs><clipPath id="${id}"><rect x="0" y="-34" width="200" height="214"/></clipPath></defs>${g}</svg>`,n}}
const X='<button class="x" type="button" aria-label="Close" data-close><svg class="gi" width="12" height="12" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 3l8 8M11 3l-8 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>';
function openEx(k,n,rx,back){const inW=location.hash.startsWith('#s-')&&!!S[decodeURIComponent(location.hash.slice(3))],cust=k.startsWith('x-'),e=cust?null:EX[k],inf=exInfo(k),ar=inf[1],ld=inf[2],lv=lastIn(k),cues=cust?(inf[4]||[]):e?e[1]:[];
 let fig='';if(!cust){if(WG[k]){const[sl,ra,nf]=WG[k];fig=`<div class="fig wg${nf===1?' one':''}"><img class="wgi" src="img/${sl}.svg" alt="${esc(n)}${nf>1?', start and finish':''}" style="aspect-ratio:${ra}" decoding="async"></div><p class="cap">${nf===1?'<span>Hold the position</span>':nf===2?'<span>Start</span><span>Finish</span>':'<span>1</span><span>2</span><span>3</span>'}</p>`}else{const{svg,n:nf}=figure(k);fig=`<div class="fig${nf>1?' two':''}">${svg}</div>${nf>1?'<p class="cap"><span>Start</span><span>Finish</span></p>':'<p class="cap"><span>Hold</span></p>'}`}}
 const hard=HARD[ar];
 panel.innerHTML=`<div class="grab"></div>${back?`<button class="linkb" type="button" data-cd="${back}">‹ All stretches</button>`:''}<div class="ph"><div><h2 id="ovt">${esc(n)}</h2><p class="prx">${esc(fx(rx))}${ar?' · '+esc(ar):''}</p></div>${X}</div>${fig}`+(musTxt(k)?`<p class="lastw mus">${esc(musTxt(k))}</p>`:'')+(cues.length?'<ol class="cues">'+cues.map(c=>`<li>${esc(c)}</li>`).join('')+'</ol>':'')+(ld&&LOADHINT[ld]?`<p class="lastw">${esc(LOADHINT[ld])}</p>`:'')+(lv!=null?`<p class="lastw">Last time: ${show(lv)} ${state.unit}${wmOf(k)==='each'?' per hand':''}</p>`:'')+(()=>{if(!inW||!progOn())return'';const it=curItem(k);if(!it)return'';const r=pgFor(k,it.rx,it.ssh);return r.reason&&r.decision!=='none'?`<p class="lastw">${esc(r.reason)}</p>`:''})()+(()=>{if(!inW)return'';const a=EASY[k];return`<div class="hard"><h3>Make it easier</h3>${a&&META[a]?`<button class="r swap" type="button" data-dswap="${k}" data-to="${a}"><span class="m"><span class="s">Swap in this workout for</span><span class="t">${esc(META[a][0])}</span></span></button>`:''}<ul>${(EASYT[exInfo(k)[1]]||EASYT._).map(c=>`<li>${esc(c)}</li>`).join('')}</ul></div>`})()+(hard&&inW?`<div class="hard"><h3>${ld?'Can’t go heavier?':'Too easy?'}</h3><ul>${hard.map(c=>`<li>${esc(c)}</li>`).join('')}</ul><p>${ld?'Keep each set 2 reps short of failure. More reps or a slower tempo still builds muscle with a lighter weight.':'Keep each set 2 reps short of failure.'}</p></div>`:'')+(!active&&state.hist.some(x=>x.w&&x.w[k]>0)?`<div class="sheetb"><a class="btn lt2" href="#p-${k}">See progress</a></div>`:'')+(WG[k]&&!cust?'<p class="credit">Illustration: <a href="https://github.com/bryllim/workout-guide" target="_blank" rel="noopener">Workout Guide</a> by Bryl Lim, after Everkinetic. CC BY-SA 4.0</p>':'')+(cust?`<div class="sheetb"><button class="btn lt2" type="button" data-delx="${k}" style="color:var(--red)">Delete exercise</button></div>`:'')+liveExActs(k,inW);
 showOv()}
function finishActive(auto){const w={},ws={},R=v=>Math.round(v*100)/100;for(const k in active.v){const v=active.v[k];if(Array.isArray(v)){const a=v.map(x=>x>0?R(x):0);if(a.some(x=>x>0)){w[k]=Math.max(...a);ws[k]=a}}else if(v>0)w[k]=R(v)}
  const pgl=pgLog(active,active.start?ymd(new Date(active.start)):ymd());for(const k in pgl.w)if(!(k in w))w[k]=pgl.w[k];
  const skp=Object.keys(active.skip||{});for(const k of skp){delete w[k];delete ws[k];if(pgl.sets)delete pgl.sets[k]}
  const st0=auto||actStale(),e={ts:st0?active.start+36e5:Date.now(),d:active.start?ymd(new Date(active.start)):ymd(),s:active.sid,...(active.start&&!st0?{dur:Math.round((Date.now()-active.start)/1000)}:{}),cd:S[active.sid].g==='mobility'?null:active.cd,w};{const m=dswToday()[active.sid];if(m&&Object.keys(m).length)e.sw=Object.assign({},m)}if(skp.length){e.skip={};skp.forEach(k=>e.skip[k]=true)}if(active.eff!=null)e.eff=active.eff;const nt=(active.note||'').trim();if(nt)e.note=nt;if(active.lvl!=null&&S[active.sid]&&active.lvl!==S[active.sid].lv)e.lvl=active.lvl;const wm={};for(const k in w){const m=wmOf(k);state.lastm[k]=m;if(m==='each')wm[k]='each'}if(Object.keys(wm).length)e.wm=wm;if(Object.keys(ws).length)e.ws=ws;for(const k in w){if(ws[k])state.lastsets[k]=ws[k];else delete state.lastsets[k]}const rxs={};for(const k in state.rxo)if(k.startsWith(active.sid+'|'))rxs[k.split('|')[1]]=state.rxo[k];if(Object.keys(rxs).length)e.rx=rxs;if(active.dist&&Object.keys(active.dist).length)e.dist=Object.assign({},active.dist);if(Object.keys(pgl.sets).length)e.sets=pgl.sets;if(pgDeloadNow())e.dl=1;if(progOn())for(const kk in state.rxo)if(kk.startsWith(active.sid+'|'))delete state.rxo[kk];state.hist.push(e);Object.assign(state.last,w);
  if(state.hist.length>20000)state.hist=state.hist.sort((a,b)=>a.ts-b.ts).slice(-20000);
  /* a swap is for this workout today only: the entry keeps it (e.sw), the workout page goes back to its own exercises (DESIGN.md 4z.2) */
  {const o=state.dsw;if(isObj(o))for(const t of[ymd(),active.start?ymd(new Date(active.start)):''])if(isObj(o[t])){delete o[t][active.sid];if(!Object.keys(o[t]).length)delete o[t]}}
  if(auto)e.auto=1;if(tm)tmClose();active=null;saveActive();persist();return e}
function autoClose(){if(!active||!active.start||Date.now()-active.start<12*36e5)return false;const nm=sName(active.sid),d0=ymd(new Date(active.start)),e=finishActive(true);state.autoNote={s:nm,d:d0,ts:e.ts};persist();return true}
function autoNoteH(){const a=state.autoNote;if(!a)return'';if(!state.hist.some(e=>e.ts===a.ts)){delete state.autoNote;return''}return`<div class="grp sorebar"><div class="r"><span class="m"><span class="t">${esc(a.s)} was left open, so it was saved ${(()=>{const f=fmtDay(a.d);return/^(Today|Yesterday)$/.test(f)?'for '+f.toLowerCase():'on '+esc(f)})()}</span><span class="s">Delete it if you did not do it.</span></span></div><button class="r act" type="button" data-anok><span class="m">Keep it</span></button><button class="r rd" type="button" data-del="${a.ts}">Delete it</button></div>`}
const actStale=()=>!!(active&&active.start&&Date.now()-active.start>6*36e5);
function openFin(){const el=active.start&&!actStale()?Math.round((Date.now()-active.start)/60000):null;
 panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">How hard was it?</h2><p class="prx">${esc(S[active.sid].t)}${el!=null?' · '+durTxt(el*60):actStale()?' · saved on '+esc(fmtDay(ymd(new Date(active.start)))):''}</p></div>${X}</div><div class="grp ovl fin">${[['Easy','Could have done more'],['OK','About right'],['Hard','Pushed close to my limit']].map(([t,sub],i)=>`<button class="r" type="button" data-finv="${i}"><span class="m"><span class="t">${t}</span><span class="s">${sub}</span></span></button>`).join('')}</div><p class="note" style="margin:8px 4px 0">Saves the workout. Your answer helps the app judge when you need an easier day or a rest.</p><div class="acts" style="margin-top:10px;justify-content:center"><button class="lnk" type="button" data-finv="x">Save without answering</button></div>`;showOv('finp')}
const durTxt=sec=>{const m=Math.round(sec/60);return m<1?'under 1 min':m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+m%60+' min':'')};
function openCd(key){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Cool-down stretches</h2><p class="prx">5 min, about 30 seconds each</p></div>${X}</div><div class="grp ovl" style="background:var(--grp2)">`+CD[key].map(([e,n])=>`<button class="r" style="background:transparent" type="button" data-ex="${e}" data-n="${esc(n)}" data-rx="30 sec each" data-back="${key}"><span class="m">${esc(n)}</span></button>`).join('')+'</div>';showOv()}
function confirmBox(title,msg,okLabel,okAttr,no,noAttr,neutral){panel.innerHTML=`<div class="confirm"><h2 id="ovt">${esc(title)}</h2><p>${esc(msg)}</p><button class="btn${neutral?'':' red'}" type="button" ${okAttr}>${esc(okLabel)}</button><button class="btn lt2" type="button" ${noAttr||'data-close'}>${esc(no||'Cancel')}</button></div>`;showOv()}
function showOv(cls){panel.className='panel'+(cls?' '+cls:'');panel.style.transform='';panel.style.transition='';ov.style.background='';if(ov.hidden){lastFocus=document.activeElement;ov.hidden=false;document.body.style.overflow='hidden';document.body.classList.add('ovon')}const c=panel.querySelector('[data-close]');if(c)c.focus({preventScroll:true})}
let planDirty=false;
function closeOv(silent){if(ov.hidden)return;prefQ=null;ov.hidden=true;nexRet=null;if(planDirty){planDirty=false;setTimeout(refresh)}document.body.style.overflow='';document.body.classList.remove('ovon');if(!silent&&lastFocus&&lastFocus.focus)lastFocus.focus({preventScroll:true})}

/* ---------- helpers: rx, weight mode, timer parsing ---------- */
const fx=r=>String(r).replace(/(\d)\s*x(?![a-z])/gi,'$1×').replace(/×\s+(?=\d)/g,'×').replace(/(\d)\s*secs?\b/g,'$1s').replace(/\s+each (side|way|leg)\b/g,'/$1').replace(/\s+each$/,'/side');
const rounds=t=>fx(t).replace(/^(\d+)×(?=\s|$)/,(m,n)=>n+(n==='1'?' round':' rounds'));
const ssSplit=it=>{if(/swap-ins/i.test(it.ss)&&!it.title)return['Set 4, abs','3x'];const p=String(it.ss).split(' · ');return it.title?[it.title,it.ss]:p.length>1?[p[0],p.slice(1).join(' · ')]:['Back to back',it.ss]};
const fmt=x=>String(Math.round(x*10)/10);
/* superset rounds: the number in "3x", "Set 1 · 3x" or "4 rounds, 60 sec rest" (DESIGN.md 4z) */
const ssN=ss=>{const m=String(ss||'').match(/(\d+)\s*x\b|(\d+)\s*rounds?\b/i);return m?+(m[1]||m[2]):3};
const ssSetN=(ss,n)=>{ss=String(ss||'');if(/(\d+)\s*x\b/i.test(ss))return ss.replace(/(\d+)(\s*x\b)/i,n+'$2');if(/(\d+)\s*rounds?\b/i.test(ss))return ss.replace(/(\d+)\s*rounds?\b/i,n+(n===1?' round':' rounds'));return ss?ss+' · '+n+'x':n+'x'};
let rdI=0,rdN=3;
const MINUS='<svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',PLUS='<svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 2v10M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>';
function openRounds(i){const sid=editSid||curSid,it=S[sid]&&S[sid].items[i];if(!it||!it.ss)return;rdI=i;rdN=ssN(it.ss);
 panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Rounds</h2><p class="prx">${esc(ssSplit(it)[0])}. The change stays until you reset the workout.</p></div>${X}</div><div class="stp"><span>Rounds</span><div class="stepper"><button type="button" data-rdd="-1" aria-label="Fewer rounds">${MINUS}</button><b id="rdN" aria-live="polite">${rdN}</b><button type="button" data-rdd="1" aria-label="More rounds">${PLUS}</button></div></div><div class="sheetb"><button class="btn" type="button" data-rdsave>Save</button></div>`;showOv()}
/* sharing a workout: a link that holds the workout itself (name, exercises, sets and reps, the person's own exercises in it), nothing about the person (DESIGN.md 4z) */
const WEB_URL='https://ballbuster3000.github.io/Workout-Menu/',hasOwn=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
const b64e=s=>btoa(unescape(encodeURIComponent(s))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
const b64d=s=>decodeURIComponent(escape(atob(s.replace(/-/g,'+').replace(/_/g,'/'))));
function wkPack(sid){const s=S[sid];if(!s)return null;const out=[],cx={};
 const one=(y,ssh)=>{const k=y[0];let rx=String(rxOf(sid,k,y[2],ssh)||y[2]||'');if(ssh&&!/^\d+\s*x/i.test(rx))rx=ssN(ssh)+'x'+rx;out.push([k,rx]);if(state.cex&&hasOwn(state.cex,k)){const c=state.cex[k];cx[k]=[c[0],c[1],c[2],c[3],c[4]||[]]}};
 for(const it of itemsOf0(sid,curLv(sid)))if(it.ss)it.items.forEach(y=>one(y,it.ss));else one(it);
 const sec=s.cw?(state.cw[s.cw].sec||''):((SECS.find(z=>z[2]===s.path)||[])[0]||'');return{v:1,t:s.t,sec,items:out,x:cx}}
const wkUrl=sid=>{const o=wkPack(sid);return o?(isNative()||!/^https?:$/.test(location.protocol)?WEB_URL:location.origin+location.pathname)+'#w='+b64e(JSON.stringify(o)):''};
async function wkShare(sid){const url=wkUrl(sid);if(!url)return;const title=S[sid].t,text=title+', a workout from Workout Menu',SH=isNative()&&capP('Share');
 if(SH){try{await SH.share({title,text,url,dialogTitle:'Share workout'})}catch(e){}return}
 if(navigator.share){try{await navigator.share({title,text,url});return}catch(e){if(e&&e.name==='AbortError')return}}
 try{await navigator.clipboard.writeText(url);undoToast('Link copied. Paste it in a message.',null)}catch(e){wkLinkBox(url)}}
function wkLinkBox(url){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Share workout</h2><p class="prx">Copy this link and send it in a message.</p></div>${X}</div><div class="grp ovl"><input class="fld" id="wkl" readonly value="${esc(url)}" aria-label="Link to the workout"></div>`;showOv();const f=document.getElementById('wkl');if(f){f.focus();f.select()}}
/* a shared link is read with care: only known fields, plain text, limited sizes; anything else is dropped */
function wkRead(code){try{if(!code||code.length>16000)return null;const o=JSON.parse(b64d(code));if(!o||o.v!==1||!Array.isArray(o.items))return null;
 const str=(v,n)=>typeof v==='string'&&v.trim()&&v.length<=n?v.trim():null,t=str(o.t,80);if(!t)return null;const cx={};
 if(o.x&&typeof o.x==='object'&&!Array.isArray(o.x))for(const k of Object.keys(o.x).slice(0,40)){const c=o.x[k];if(!/^x-[A-Za-z0-9_-]{1,30}$/.test(k)||!Array.isArray(c))continue;const n=str(c[0],60);if(!n)continue;
  cx[k]=[n,AREAS.includes(c[1])?c[1]:'Legs',LOADS.some(z=>z[0]===c[2])?c[2]:'',oneRx(str(c[3],40)||'3x10'),(Array.isArray(c[4])?c[4]:[]).map(z=>str(z,200)).filter(Boolean).slice(0,8)]}
 const items=o.items.slice(0,40).filter(y=>Array.isArray(y)&&typeof y[0]==='string'&&(hasOwn(META,y[0])||hasOwn(cx,y[0]))).map(y=>[y[0],oneRx(str(y[1],40)||(hasOwn(META,y[0])?META[y[0]][3]:cx[y[0]][3]))]);
 if(!items.length)return null;const used={};items.forEach(y=>{if(cx[y[0]])used[y[0]]=cx[y[0]]});return{t,sec:SECS.some(z=>z[0]===o.sec)?o.sec:'m-strength',items,x:used}}catch(e){return null}}
let impW=null;
function openImport(w){impW=w;const nm=k=>w.x[k]?w.x[k][0]:exName(k);
 panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Add this workout?</h2><p class="prx">${esc(w.t)} · ${w.items.length} exercise${w.items.length===1?'':'s'}. Someone shared it with you.</p></div>${X}</div><div class="grp ovl">${w.items.map(([k,rx])=>`<div class="r"><span class="m"><span class="t">${esc(nm(k))}</span></span><span class="v">${esc(fx(rx))}</span></div>`).join('')}</div><p class="note">It is saved as your own workout, which you can change or delete. Nothing else changes.</p>${w.code&&inTab()?'<p class="note" id="imptab">This opened in the browser, which keeps its data apart from the app on your home screen. To add it there, copy the link and paste it in the app under Library, Add a shared workout.</p>':''}<div class="sheetb"><button class="btn" type="button" data-impok>Add workout</button>${w.code&&inTab()?'<button class="btn lt2" type="button" data-impcp>Copy link</button>':''}</div>`;showOv()}
function wkAdd(){const w=impW;impW=null;if(!w)return;state.cex=state.cex||{};state.cw=state.cw||{};const map={};let i=0;
 for(const k in w.x){const c=w.x[k],same=Object.keys(state.cex).find(q=>!state.cex[q][5]&&String(state.cex[q][0]).toLowerCase()===c[0].toLowerCase());if(same)map[k]=same;else{const nk='x-'+(Date.now()+i++);state.cex[nk]=c.slice();map[k]=nk}}
 const id=String(Date.now()),names=new Set(Object.values(state.cw).filter(c=>!c.del).map(c=>c.t));let t=w.t,n=2;while(names.has(t))t=w.t+' ('+(n++)+')';
 state.cw[id]={t,sec:w.sec,items:w.items.map(([k,rx])=>[map[k]||k,rx])};regCW();persist();closeOv(true);location.hash='s-c-'+id;undoToast('Added '+t,null)}
/* a link opened in the app: the workout is offered once the page is drawn; on a new phone, after the first questions */
function wkFromLink(){if(!location.hash.startsWith('#w='))return false;const code=location.hash.slice(3),w=wkRead(code);if(w)w.code=code;history.replaceState(history.state,'','#menu');
 if(!w){setTimeout(()=>undoToast('This link does not hold a workout the app can read',null),300);return true}
 if(!state.onb&&!state.ans){LS.set('wm-imp',w);return true}setTimeout(()=>openImport(w),350);return true}
function wkPending(){const w=LS.get('wm-imp',null);try{localStorage.removeItem('wm-imp')}catch(e){}if(w&&Array.isArray(w.items)&&w.items.length&&typeof w.t==='string')setTimeout(()=>openImport(Object.assign({x:{}},w)),450)}
/* a link opened in a browser tab, not in the app on the home screen: they keep separate data, so say so and offer the link to paste in the app */
const inTab=()=>!isNative()&&!(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)&&!navigator.standalone;
const wkLinkOf=code=>(/^https?:$/.test(location.protocol)?location.origin+location.pathname:WEB_URL)+'#w='+code;
async function wkCopy(){const w=impW;if(!w||!w.code)return;const url=wkLinkOf(w.code);try{await navigator.clipboard.writeText(url);closeOv(true);undoToast('Link copied. Open the app and paste it in Library.',null)}catch(e){impW=null;wkLinkBox(url)}}
function openPasteW(){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Add a shared workout</h2><p class="prx">Paste the link someone sent you.</p></div>${X}</div><div class="grp ovl"><input class="fld" id="wpl" type="url" inputmode="url" autocomplete="off" placeholder="Link to a workout" aria-label="Link to a workout"></div><div class="sheetb"><button class="btn" type="button" data-wpgo>Show workout</button></div>`;showOv();const f=document.getElementById('wpl');if(f)f.focus()}
/* an installed web app that is already open gets the link through launchQueue (manifest launch_handler); the link it was started with is read by route() */
{const boot=location.href;if('launchQueue' in window)try{launchQueue.setConsumer(p=>{const u=p&&p.targetURL||'',m=/#w=([A-Za-z0-9_-]+)/.exec(u);if(m&&u!==boot)location.hash='w='+m[1]})}catch(e){}}
function wkPaste(){const f=document.getElementById('wpl'),m=/#w=([A-Za-z0-9_-]+)/.exec(f?f.value:''),w=m&&wkRead(m[1]);if(!w){undoToast('This link does not hold a workout the app can read',null);return}openImport(w)}
/* during a workout: swap or remove an exercise for today only (DESIGN.md 4z) */
function liveExActs(k,inW){if(!active||!inW||decodeURIComponent(location.hash.slice(3))!==active.sid)return'';const x=itemsOf(active.sid,curLv(active.sid)).flatMap(it=>it.ss?it.items:[it]).find(y=>y[0]===k);
 return x?`<div class="grp ovl"><button class="r act" type="button" data-lswp="${x[5]||x[0]}"><span class="m">Swap for today</span></button><button class="r rd" type="button" data-lrm="${k}"><span class="m">Remove for today</span></button></div>`:''}
const rxOf=(sid,k,rx,ssh)=>(state.rxo||{})[sid+'|'+k]||progRx(sid,k,rx,ssh)||rx;
const wmOf=k=>state.wm[k]||(ldOf(k)==='pair'?'each':'total');
const canToggle=k=>{const l=ldOf(k);return l==='bar'||l==='pair'};
const conv=(v,from,to)=>from===to?v:to==='each'?v/2:v*2;
/* weights belong to the kind of workout they were done in: bench in a Core workout is not bench in an Upper workout (DESIGN.md 4u). The kind is the session's group; it applies on a workout page and in the Analysis page. */
let PGG=null;
const ctxG=()=>PGG||(location.hash.startsWith('#s-')&&curSid&&S[curSid]&&S[curSid].g)||'';
const inCtx=e=>{const g=ctxG();return!g||!!(S[e.s]&&S[e.s].g===g)};
const lastE=k=>sorted().find(e=>e.w&&e.w[k]>0&&inCtx(e))||null;
const lastIn=k=>{if(ctxG()){const e=lastE(k);return e?conv(e.w[k],entMode(e,k),wmOf(k)):null}const v=state.last[k];if(v==null)return null;return conv(v,state.lastm[k]||(ldOf(k)==='pair'?'each':'total'),wmOf(k))};
function hint(k,v){if(v==null||isNaN(v)||v<=0)return'';const u=state.unit;if(wmOf(k)==='each')return'= '+fmt(v*2)+' '+u+' total';
 if(ldOf(k)==='bar'){const b=u==='kg'?20:45;if(v>b)return'Bar '+b+' + '+fmt((v-b)/2)+' '+u+' per side'}return''}
function timedOf(rx,name,ssh){const r=String(rx),nm=String(name),mul=u=>/min/i.test(u)?60:1,each=/each/i.test(r+' '+nm);
 let m=nm.match(/(\d+)\s*min hard\s*\/\s*(\d+)\s*min easy/i);if(m){const q=r.match(/^(\d+)\s*x/);return{sets:q?+q[1]:6,sec:+m[1]*60,rest:+m[2]*60,each:false}}
 m=r.match(/^(\d+)\s*x\s*(\d+)(?:\s*-\s*\d+)?\s*(sec|min)/i);if(m)return{sets:+m[1],sec:+m[2]*mul(m[3]),each};
 m=r.match(/^(\d+)(?:\s*-\s*\d+)?\s*(sec|min)/i);if(!m)return null;const q=ssh&&String(ssh).match(/(\d+)\s*x/);return{sets:q?+q[1]:1,sec:+m[1]*mul(m[2]),each}}
const PLAY='<svg width="10" height="12" viewBox="0 0 10 12" aria-hidden="true"><path d="M1.5 1l7.5 5-7.5 5z" fill="currentColor"/></svg>';
function refresh(){const y=scrollY;skipAnim=true;route();scrollTo(0,y)}
const chipsH=(attr,list,sel,multi)=>list.map(a=>`<button class="chip" type="button" ${attr}="${esc(a)}" aria-pressed="${multi?sel.includes(a):sel===a}">${esc(a)}</button>`).join('');

/* ---------- library ---------- */
let libQ='',libA='All';
function libFilter(q,a){q=String(q||'').trim().toLowerCase();return libKeys().filter(k=>{const x=exInfo(k)||[],n=String((Array.isArray(x)?x[0]:x.n)||k),ar=String((Array.isArray(x)?x[1]:x.a)||'');return(a==='All'||ar===a)&&(!q||n.toLowerCase().includes(q)||ar.toLowerCase().includes(q))})}
const exSub=k=>{const[,a,l]=exInfo(k);return[a,LOADN[l]].filter(Boolean).join(' · ')};
/* workouts in the Library search (DESIGN.md 4ab.1): by name, or by an exercise they hold; names first */
function libWk(q){q=String(q||'').trim().toLowerCase();if(!q)return[];const o=[];for(const id in S){if(id.startsWith('cd-'))continue;const s=S[id];let by='';if(String(s.t||'').toLowerCase().includes(q))by='name';else{let ks=[];try{ks=sessEx(id)}catch(e){}const k=ks.find(k=>exName(k).toLowerCase().includes(q));if(k)by=k}if(by)o.push({id,by})}
 return o.sort((a,b)=>(a.by==='name'?0:1)-(b.by==='name'?0:1)||String(S[a.id].t).localeCompare(String(S[b.id].t)))}
const libSec=id=>{try{const m=MENU[sUp(id)];return m?m.t:''}catch(e){return''}};
const libWkRow=({id,by})=>{const s=S[id],sub=[s.cw?'Yours':libSec(id),by!=='name'?'Includes '+exName(by):'',hidden(id)?'Hidden from suggestions':''].filter(Boolean).join(' · ');return`<a class="r go" href="#s-${esc(id)}" data-libwk><span class="m"><span class="t">${esc(s.t)}</span>${sub?`<span class="s">${esc(sub)}</span>`:''}${tagsAt(id,2)}</span></a>`};
/* the Library is a set of folders (DESIGN.md 4ab.1): Library → Workouts → a section → a workout, and Library → Exercises →
   a body area → an exercise. Search on the Library page looks through everything and shows the results in place of the folders */
const libSlug=a=>a?String(a).toLowerCase():'other';
const libArea=sl=>sl==='other'?'':AREAS.find(a=>libSlug(a)===sl);
const libSecs=()=>MENU.root.items.filter(x=>x[0].startsWith('m-'));
function menuIds(id,seen){seen=seen||new Set();const m=MENU[id];if(!m)return seen;const its=m.groups?[].concat(...m.groups.map(g=>g[1])):m.items;
 for(const[h]of its){if(h.startsWith('s-')&&S[h.slice(2)])seen.add(h.slice(2));else if(h==='cooldown')seen.add(h);else if(MENU[h])menuIds(h,seen)}
 for(const[h]of myRows(id==='m-restricted'?['rdb','rbw','m-restricted']:[id]))seen.add(h.slice(2));return seen}
const wkCount=n=>n+' workout'+(n===1?'':'s'),exCount=n=>n+' exercise'+(n===1?'':'s');
const libOwnEx=()=>Object.keys(state.cex||{}).filter(k=>!state.cex[k][5]);
const libExRows=ks=>'<div class="grp">'+ks.map(k=>`<button class="r" type="button" data-ex="${k}" data-n="${esc(exName(k))}" data-rx="${esc(exInfo(k)[3])}"><span class="m"><span class="t">${esc(exName(k))}</span><span class="s">${esc(exSub(k))}</span></span></button>`).join('')+'</div>';
const folderRow=(href,icon,t,sub)=>`<a class="r go" href="#${href}">${icon?ico(icon):''}<span class="m"><span class="t">${esc(t)}</span>${sub?`<span class="s">${esc(sub)}</span>`:''}</span></a>`;
function libList(){const q=String(libQ||'').trim();
 if(!q){const nw=new Set(libSecs().flatMap(([h])=>[...menuIds(h)])).size,nx=libKeys().length;
  return`<div class="sh"></div><div class="grp ic libf">${folderRow('lib-w','dumbbell','Workouts',wkCount(nw)+' in '+libSecs().length+' sections')}${folderRow('lib-x','list','Exercises',exCount(nx)+' in '+AREAS.length+' body areas')}</div>`}
 const ks=libFilter(q,'All'),wk=libWk(q);
 if(!ks.length&&!wk.length)return`<div class="sh"></div><div class="grp"><div class="r"><span class="s" style="margin:0">No exercises or workouts match.</span></div></div>`;
 const wh=wk.length?'<div class="sh">Workouts</div><div class="grp">'+wk.map(libWkRow).join('')+'</div>':'';
 const ex=AREAS.concat(['']).map(a=>{const g=ks.filter(k=>exInfo(k)[1]===a).sort((x,y)=>exName(x).localeCompare(exName(y)));if(!g.length)return'';
  return`<div class="sh">${esc('Exercises · '+(a||'Other'))}</div>`+libExRows(g)}).join('');
 return wk.some(w=>w.by==='name')?wh+ex:ex+wh}
function vLib(){let h='<h1 class="lt">Library</h1>';
 h+=`<div class="search"><input id="libq" type="search" autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" placeholder="Search exercises and workouts" autocomplete="off" value="${esc(libQ)}" aria-label="Search exercises and workouts"></div>`;
 h+=`<div id="libl">${libList()}</div>`;
 h+=`<div class="sh">Make your own</div><div class="grp"><a class="r go" href="#build"><span class="m acc">Create a workout</span></a><button class="r act" type="button" data-newex><span class="m">Add your own exercise</span></button><button class="r act" type="button" data-wpaste><span class="m">Add a shared workout</span></button></div>`;
 return{h}}
function vLibW(){let h='<h1 class="lt">Workouts</h1><p class="sub">Every workout, by section.</p><div class="sh"></div><div class="grp">';
 h+=libSecs().map(([id,t,d])=>`<a class="r go" href="#${id}"><span class="m"><span class="t">${esc(t)}</span><span class="s">${esc(wkCount(menuIds(id).size)+(d?' · '+d:''))}</span></span></a>`).join('')+'</div>';
 const mine=cwIds();if(mine.length)h+='<div class="sh">Yours</div>'+rowsGo(mine.map(id=>['s-c-'+id,state.cw[id].t,secLabel(state.cw[id].sec||'m-strength')]));
 return{h}}
function vLibX(){const ks=libKeys(),own=libOwnEx();let h='<h1 class="lt">Exercises</h1><p class="sub">Every exercise, by body area. Tap one to see how to do it.</p><div class="sh"></div><div class="grp">';
 h+=AREAS.concat(['']).map(a=>{const n=ks.filter(k=>exInfo(k)[1]===a).length;return n?folderRow('lib-x-'+libSlug(a),'',a||'Other',exCount(n)):''}).join('')+'</div>';
 if(own.length)h+='<div class="sh"></div><div class="grp">'+folderRow('lib-x-yours','','Your exercises',exCount(own.length))+'</div>';
 return{h}}
function vLibArea(sl){const yours=sl==='yours',a=yours?null:libArea(sl);if(!yours&&a==null)return vLibX();
 const ks=(yours?libOwnEx():libKeys().filter(k=>exInfo(k)[1]===a)).sort((x,y)=>exName(x).localeCompare(exName(y)));
 return{h:`<h1 class="lt">${esc(yours?'Your exercises':a||'Other')}</h1><p class="sub">${esc(exCount(ks.length))}</p><div class="sh"></div>`+(ks.length?libExRows(ks):'<div class="grp"><div class="r"><span class="s" style="margin:0">No exercises here yet.</span></div></div>')}}

/* ---------- builder ---------- */
let draft=null,presetSec='',buildFrom='lib',draftBase='',leaveTo=null;
const draftSnap=()=>draft?JSON.stringify([draft.t.trim(),draft.sec,draft.items]):'';
const draftDirty=()=>!!draft&&draftSnap()!==draftBase;
function vBuild(id){const cid=id.startsWith('build-c-')?id.slice(8):null;
 if(!/^build/.test(cur||'')){if(!cid)buildFrom=cur||'lib';draft=null}
 if(!draft||draft.id!==cid){draft=cid&&state.cw[cid]?{id:cid,t:state.cw[cid].t,sec:state.cw[cid].sec||'m-strength',items:state.cw[cid].items.map(x=>[...x])}:{id:null,t:'',sec:presetSec,items:[]};presetSec='';draftBase=draftSnap()}
 let h=`<h1 class="lt">${cid?'Edit workout':'New workout'}</h1>`;
 h+=`<div class="sh">Name</div><div class="grp"><input class="fld" id="dname" placeholder="For example: Beach legs" autocomplete="off" value="${esc(draft.t)}" aria-label="Workout name"></div>`;
 h+=`<div class="sh">Section</div><div class="grp"><button class="r" type="button" data-opensec><span class="m">${draft.sec?esc(secLabel(draft.sec)):'<span style="color:var(--red)">Choose a section</span>'}</span></button></div><p class="note">${draft.sec&&goalOn()?`Shows in ${esc(secLabel(draft.sec))}. Counts as ${TYN[TY[(SECS.find(x=>x[0]===draft.sec)||SECS[0])[3]]]} in your weekly plan, so it can be suggested.`:'The workout is added to this part of the menu.'}</p>`;
 h+=`<div class="sh">Exercises</div><div class="grp ex">`+(draft.items.length?draft.items.map(([k,rx],i)=>`<div class="r bd"><span class="n">${i+1}</span><button class="nm" type="button" data-ex="${k}" data-n="${esc(exName(k))}" data-rx="${esc(rx)}"><span>${esc(exName(k))}</span></button><button class="v rxb" type="button" data-drx="${i}" aria-label="Change sets and reps">${esc(fx(rx))}${PEN}</button><button class="ib" type="button" data-dup="${i}" aria-label="Move ${esc(exName(k))} up"${i?'':' disabled'}><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 12V2.5M2.8 6.6 7 2.5l4.2 4.1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><button class="ib" type="button" data-drm="${i}" aria-label="Remove ${esc(exName(k))}"><svg class="gi" width="12" height="12" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 3l8 8M11 3l-8 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></div>`).join(''):'<div class="r"><span class="s" style="margin:0">No exercises yet. Add them from the library or let the app suggest some.</span></div>')+'</div>';
 h+=`<div class="grp" style="margin-top:12px">${draft.id||draft.items.length?'':`<button class="r" type="button" data-cpopen><span class="m"><span class="t acc">Copy a workout</span><span class="s">Start from one you like, then change it</span></span></button>`}<button class="r act" type="button" data-pick><span class="m">Add from library</span></button><button class="r" type="button" data-sug><span class="m"><span class="t acc">Suggest by body area</span><span class="s">Pick areas and equipment, get a list</span></span></button></div>`;
 return{h,b:`<div class="wrap"><button class="btn" type="button" id="dsave">Save workout</button></div>`}}
function openSec(err){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Add to section</h2><p class="prx">Your workout appears in this part of the menu.</p></div>${X}</div><div class="grp ovl" style="background:var(--grp2)">${SECS.map(([id,l])=>`<button class="r pk" style="background:transparent" type="button" data-sec="${id}" aria-pressed="${draft.sec===id}"><span class="ck"></span><span class="m">${esc(l)}</span></button>`).join('')}</div>${err?`<p class="err">${esc(err)}</p>`:''}`;showOv()}
function saveDraft(){draft.t=(document.getElementById('dname')||{}).value||draft.t;
 if(!draft.sec){openSec('Choose a section first.');return}
 if(!draft.items.length){confirmBox('Add an exercise first','A workout needs at least one exercise.','Add from library','data-pick','Cancel','',1);return}
 const id=draft.id||String(Date.now()),t=draft.t.trim()||'My '+secLabel(draft.sec).split(' · ').pop()+' workout';
 state.cw[id]={t,sec:draft.sec,items:draft.items.map(x=>[...x]),u:Date.now()};for(const k in state.rxo)if(k.startsWith('c-'+id+'|'))delete state.rxo[k];
 regCW();persist();draft=null;replaceNav=true;location.hash='s-c-'+id}
const cwIds=()=>Object.keys(state.cw||{}).filter(id=>!state.cw[id].del).sort((a,b)=>b-a);
function myRows(secs){return cwIds().filter(id=>secs.includes(state.cw[id].sec||'m-strength')).map(id=>['s-c-'+id,state.cw[id].t,'Yours · '+state.cw[id].items.length+' exercise'+(state.cw[id].items.length===1?'':'s')])}

/* ---------- calendar and rest days ---------- */
let calM=null;
const longDay=ds=>memo('l'+ds,()=>pday(ds).toLocaleDateString(undefined,{weekday:'long',day:'numeric',month:'long',year:'numeric'}));
function dayMap(){const m={};for(const e of state.hist)(m[e.d]=m[e.d]||[]).push(e);return m}
const isStr=e=>{const s=S[e.s];return!s||s.g!=='mobility'};
/* rest days: never two in a row, and at most 3 in any 7 days; otherwise the day only takes a workout (DESIGN.md 4i) */
function restBlock(ds){const rd=state.rd||{};if(rd[ds])return'';if(rd[addD(ds,-1)]||rd[addD(ds,1)])return'A rest day cannot follow or come before another rest day.';for(let i=-6;i<=0;i++){let n=0;for(let j=0;j<7;j++)if(rd[addD(ds,i+j)])n++;if(n>=3)return'Three rest days in a week is the most. Any other day is for training.'}return''}
/* day kinds (DESIGN.md 4ab.4): w workout (strength, core and the rest), c cardio only, s stretching only, z rest day.
   cardio is the Cardio group of Progress (cardio and intervals); a workout day that also had cardio is w with dayCard() true */
const isCard=e=>{const s=S[e.s];return!!s&&(s.g==='cardio'||s.g==='intervals')};
function dayKind(ds,map){const es=map[ds]||[];if(es.some(e=>isStr(e)&&!isCard(e)))return'w';if(es.some(isCard))return'c';if(es.length)return's';if(state.rd[ds])return'z';return''}
const dayCard=(ds,map)=>(map[ds]||[]).some(isCard);
const KIND_A={w:', workout',c:', cardio',s:', stretching only',z:', rest day'};
function dayKinds(es){const k=[];if(es.some(e=>isStr(e)&&!isCard(e)))k.push('Workout');if(es.some(isCard))k.push('Cardio');if(es.some(e=>!isStr(e)))k.push('Stretching');return k.map((x,i)=>i?x.toLowerCase():x).join(' and ')}
function weekStrip(){const map=dayMap(),today=ymd();let o='';for(let i=6;i>=0;i--){const d=new Date();d.setDate(d.getDate()-i);const ds=ymd(d),k=dayKind(ds,map);o+=`<button type="button" class="wd ${k}${ds===today?' today':''}" data-wday="${ds}" aria-label="${esc(longDay(ds))}${ds===today?', today':''}${k==='w'&&dayCard(ds,map)?', workout and cardio':KIND_A[k]||''}, open in calendar"><em>${'SMTWTFS'[d.getDay()]}</em><i>${k?'✓':''}</i></button>`}return`<div class="wk" aria-label="Last 7 days">${o}</div>`}
/* the calendar reads like a phone's own calendar (DESIGN.md 4ab.4, 4q): today is the filled circle behind the date, and what
   happened that day is a row of marks under it, one per kind, each its own shape: workout ●, cardio ○, stretching ◐,
   rest day ▬, and sore is a coral dot in the same row, last. The month totals under the card are also the key */
const dayHas=(ds,map)=>{const es=map[ds]||[];return{w:es.some(e=>isStr(e)&&!isCard(e)),c:es.some(isCard),s:es.some(e=>!isStr(e)),z:!es.length&&!!state.rd[ds]}};
const KM={w:'Workout',c:'Cardio',s:'Stretching',z:'Rest day'};
const kMark=k=>`<i class="km ${k}" aria-hidden="true"></i>`;
function vCal(){const now=new Date();if(!calM)calM=[now.getFullYear(),now.getMonth()];const[y,m]=calM,map=dayMap(),today=ymd();
 const off=(new Date(y,m,1).getDay()+6)%7,dim=new Date(y,m+1,0).getDate();let cells='';for(let i=0;i<off;i++)cells+='<span></span>';const N={w:0,c:0,s:0,z:0,so:0};
 for(let d=1;d<=dim;d++){const ds=ymd(new Date(y,m,d)),k=dayKind(ds,map),fut=ds>today,H=dayHas(ds,map),ks=['w','c','s','z'].filter(x=>H[x]),so=soreOn(ds).length>0;
  if(!fut){ks.forEach(x=>N[x]++);if(so)N.so++}
  const lab=ks.map(x=>KM[x].toLowerCase()).join(', ');
  cells+=`<button class="dy ${k}${ds===today?' today':''}${fut?' fut':''}" style="--i:${d}" type="button" data-day="${ds}"${fut?' disabled':''} aria-label="${esc(longDay(ds))}${ds===today?', today':''}${lab?', '+esc(lab):''}${so?', sore':''}"><span class="dn">${d}</span><span class="kms">${ks.map(kMark).join('')}${so?kMark('so'):''}</span></button>`}
 const cur=y===now.getFullYear()&&m===now.getMonth();
 let h=`<h1 class="lt">Calendar</h1>`;
 {const used=off+dim;for(let i=used;i<Math.ceil(used/7)*7;i++)cells+='<span></span>'}/* only the weeks this month needs, as a phone calendar shows it */
 h+=`<div class="grp calg"><div class="calh"><span class="calm"><b>${esc(new Date(y,m,1).toLocaleDateString(undefined,{month:'long',year:'numeric'}))}</b><button class="lnk calt" type="button" data-cmt${cur?' disabled aria-hidden="true" tabindex="-1"':''}>Back to today</button></span><span class="calnav"><button type="button" class="calb" data-cm="-1" aria-label="Previous month"><svg width="9" height="15" viewBox="0 0 9 15" aria-hidden="true"><path d="M7.5 1.5 1.5 7.5l6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><button type="button" class="calb" data-cm="1" aria-label="Next month"${cur?' disabled':''}><svg width="9" height="15" viewBox="0 0 9 15" aria-hidden="true"><path d="M1.5 1.5l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></span></div><div class="dow">${['M','T','W','T','F','S','S'].map(x=>`<span>${x}</span>`).join('')}</div><div class="cells">${cells}</div></div>`;
 const kr=(mk,t,n,href)=>`<${href?`a class="r go" href="${href}"`:'div class="r"'}><span class="kk" aria-hidden="true">${mk}</span><span class="m">${t}</span><span class="v">${n}</span></${href?'a':'div'}>`;
 h+=`<div class="sh">${cur?'This month so far':'Month summary'}</div><div class="grp calk">${kr(kMark('w'),'Workout days',N.w)}${kr(kMark('c'),'Cardio days',N.c)}${kr(kMark('s'),'Stretching days',N.s)}${kr(kMark('z'),'Rest days',N.z)}${kr(kMark('so'),'Sore days',N.so,N.so?'#sore':'')}</div><p class="note">The filled circle is today. A day can have more than one mark. Tap a day to see what you did, or to mark it as a rest day.</p>`;
 return{h}}
function openDay(ds){const es=(dayMap()[ds]||[]).sort((a,b)=>a.ts-b.ts),rd=!!(state.rd||{})[ds],fut=ds>ymd(),r=soreDay(ds),A=Object.keys(r).filter(k=>SORE[k]),own=!!sdRec(ds);
 let h=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">${esc(longDay(ds))}</h2><p class="prx">${es.length?dayKinds(es)+' · '+es.length+' session'+(es.length>1?'s':''):rd?'Rest day':fut?'Upcoming':'Nothing logged'}</p></div>${X}</div>`;
 if(!fut){h+=`<p class="lbl" style="margin:16px 0 8px">Workouts</p><div class="grp ovl" style="background:var(--grp2)">${es.map(e=>`<a class="r go" style="background:transparent" href="#h-${e.ts}"><span class="m"><span class="t">${esc(sName(e.s))}</span>${e.dur||cdTxt(e)?`<span class="s">${[e.dur?durTxt(e.dur):'',cdTxt(e)].filter(Boolean).map(esc).join(' · ')}</span>`:''}</span></a>`).join('')}<button class="r act" style="background:transparent" type="button" data-addw="${ds}"><span class="m">Add a workout to this day</span></button></div>`;
  h+=`<p class="lbl" style="margin:16px 0 8px">Soreness</p><div class="grp ovl" style="background:var(--grp2)"><button class="r" style="background:transparent" type="button" data-sore="${ds}"><span class="m"><span class="t"${A.length?' style="color:var(--alt)"':''}>${A.length?esc(A.map(k=>SORE[k][0]+' ('+SEV[r[k]||0].toLowerCase()+')').join(', ')):'Not sore'}</span></span></button></div>`;if(A.length){const bs=beforeSore({start:ds}).filter(e=>e.d<ds);if(bs.length)h+=`<p class="lbl" style="margin:16px 0 8px">In the 2 days before</p><div class="grp ovl" style="background:var(--grp2)">${bs.map(e=>`<a class="r go" style="background:transparent" href="#h-${e.ts}"><span class="m"><span class="t">${esc(sName(e.s))}</span><span class="s">${esc(fmtDay(e.d))}</span></span></a>`).join('')}</div>`}}
 if(!es.length){const rb=rd?'':restBlock(ds);h+=rb?`<p class="note" style="margin:16px 0 0">${esc(rb)}</p>`:`<div class="sheetb" style="margin-top:16px"><button class="btn${rd?' lt2':''}" type="button" data-rdt="${ds}">${rd?'Remove rest day':'Mark as rest day'}</button></div>`}
 panel.innerHTML=h;showOv()}
function openAddW(ds){const ids=Object.keys(S).filter(id=>!S[id].cw&&!id.startsWith('cd-')&&S[id].items&&S[id].items.length).sort((a,b)=>sName(a).localeCompare(sName(b)));const P=(state.plan||[]).filter(id=>S[id]);
 panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Add a workout</h2><p class="prx">${esc(longDay(ds))}. You can set weights and reps next.</p></div>${X}</div><div class="grp ovl pkl" style="background:var(--grp2);max-height:60vh;overflow:auto">${[...P,...ids.filter(x=>!P.includes(x))].map(id=>`<button class="r" style="background:transparent" type="button" data-addws="${id}" data-d="${ds}"><span class="m"><span class="t">${esc(sName(id))}</span>${P.includes(id)?'<span class="s">In your plan</span>':''}</span></button>`).join('')}</div>`;showOv()}


