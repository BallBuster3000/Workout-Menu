/* Workout Menu: the store app (Capacitor) on iPhone and Android (DESIGN.md 4x).
   On the web nothing here runs: isNative() is false and the rows that need it are not shown. */
const isNative=()=>!!(window.Capacitor&&typeof window.Capacitor.isNativePlatform==='function'&&window.Capacitor.isNativePlatform());
/* a plugin by name: Capacitor's runtime (js/capacitor.js, added to the store app by scripts/copy-web.mjs) registers it on first use */
const capP=n=>{if(!isNative())return null;const C=window.Capacitor;if(C.Plugins&&C.Plugins[n])return C.Plugins[n];if(typeof C.registerPlugin!=='function'||(typeof C.isPluginAvailable==='function'&&!C.isPluginAvailable(n)))return null;try{return C.registerPlugin(n)}catch(e){return null}};

/* ---------- workout reminders: scheduled on the phone, no server. Kept per phone, not synced or backed up ---------- */
const REM_DAYS=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'],REM_ORDER=[1,2,3,4,5,6,0];
function remGet(){const r=LS.get('wm-rem',null)||{};return{on:!!r.on,days:Array.isArray(r.days)?r.days.filter(d=>d>=0&&d<=6):[1,3,5],t:typeof r.t==='number'&&r.t>=0&&r.t<1440?r.t:18*60}}
let rem=remGet();
function remSave(){LS.set('wm-rem',rem)}
const remClock=t=>{const d=new Date();d.setHours(Math.floor(t/60),t%60,0,0);return d.toLocaleTimeString(undefined,{hour:'numeric',minute:'2-digit'})};
function remDaysTxt(){const ds=REM_ORDER.filter(d=>rem.days.includes(d));if(ds.length===7)return'Every day';if(!ds.length)return'No days chosen';const n=ds.map(d=>REM_DAYS[d].slice(0,3));return n.length===1?n[0]:n.slice(0,-1).join(', ')+' and '+n[n.length-1]}
function remLine(){return rem.on?remDaysTxt()+' at '+remClock(rem.t):'A notification on the days you choose'}
/* reminders follow the plan (DESIGN.md 4aa.4): one notification on each chosen day for the next 4 weeks, naming the next
   workout in the plan; none today once today is trained, and none for the rest of a week whose target is done.
   They are rebuilt at each launch, after a sync and whenever the app goes to the background, so they stay current.
   Returns 'denied' when the phone blocks notifications */
const REM_IDS=n=>n>=100&&n<200;
function remNext(){try{const r=recommend(),id=r&&r.main;return id&&S[id]?sName(id):''}catch(e){return''}}
function remList(now){now=now||new Date();const today=ymd(now),trained=state.hist.some(e=>e.d===today&&!e.sample),nm=remNext();let wkFull=false;try{wkFull=wkDone().length>=target()}catch(e){}
 const out=[];for(let i=0;i<28;i++){const d=new Date(now);d.setDate(d.getDate()+i);d.setHours(Math.floor(rem.t/60),rem.t%60,0,0);
  if(!rem.days.includes(d.getDay())||d<=now||(i===0&&trained)||(wkFull&&wkStart(ymd(d))===wkStart(today)))continue;
  out.push({id:100+i,title:'Workout Menu',body:nm&&i<7?'Next in your plan: '+nm+'. Open the app to start.':'Time for your workout. Open the app to see what is suggested for today.',schedule:{at:d,allowWhileIdle:true}})}
 return out}
async function remSchedule(){const LN=capP('LocalNotifications');if(!LN)return;
 try{const p=await LN.getPending(),old=((p&&p.notifications)||[]).filter(n=>REM_IDS(+n.id));if(old.length)await LN.cancel({notifications:old.map(n=>({id:n.id}))});
  if(!rem.on||!rem.days.length)return'ok';
  let perm=await LN.checkPermissions();if(perm.display!=='granted')perm=await LN.requestPermissions();
  if(perm.display!=='granted'){rem.on=false;remSave();return'denied'}
  const list=remList();if(list.length)await LN.schedule({notifications:list});
  return'ok'}catch(e){return'fail'}}
function remH(){if(!isNative())return'';const on=rem.on;
 return`<div class="sh">Reminders</div><div class="grp"><div class="r"><span class="m"><span class="t">Workout reminders</span><span class="s" id="remline">${esc(remLine())}</span></span><button type="button" class="sw" role="switch" aria-checked="${on}" data-rem="${on?0:1}" aria-label="Workout reminders"></button></div>`+
 (on?`<div class="r wrp"><span class="m"><span class="t">Days</span></span><span class="choice rdays" role="group" aria-label="Reminder days">${REM_ORDER.map(d=>`<button type="button" data-remd="${d}" aria-pressed="${rem.days.includes(d)}" aria-label="${REM_DAYS[d]}">${REM_DAYS[d].slice(0,2)}</button>`).join('')}</span></div><div class="r"><span class="m"><span class="t">Time</span></span><span class="stepper sm"><button type="button" data-remt="-30" aria-label="Earlier"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button><b>${esc(remClock(rem.t))}</b><button type="button" data-remt="30" aria-label="Later"><svg class="gi" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M7 2v10M2 7h10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button></span></div>`:'')+
 `</div><p class="note">${on?'Reminders come from this phone, even without a connection. Turn notifications off for the app in your phone\'s settings to stop them everywhere.':'Reminders are set on each phone separately.'}</p>`}
/* taps on the reminder rows; returns true when handled */
function remTap(d){
 if(d.rem!==undefined){rem.on=d.rem==='1';remSave();refresh();remSchedule().then(r=>{if(r==='denied'){refresh();undoToast('Notifications are off for this app. Turn them on in your phone\'s settings',null)}});return true}
 if(d.remd!==undefined){const k=+d.remd;rem.days=rem.days.includes(k)?rem.days.filter(x=>x!==k):rem.days.concat(k);remSave();refresh();remSchedule();return true}
 if(d.remt!==undefined){rem.t=(rem.t+(+d.remt)+1440)%1440;remSave();refresh();remSchedule();return true}
 return false}

/* ---------- the timer while the phone is locked (DESIGN.md 4aa.1): when the app goes to the background during a timer, each
   coming step (rest over, next set, done) is scheduled as a notification; they are cancelled when the app comes back ---------- */
const TMN_IDS=n=>n>=300&&n<400;
function tmAlertTxt(o,s,next){if(o.restOnly)return'Rest over. '+(o.next?'Next: '+o.next+'.':'Start the next set.');const sd=x=>o.each?', side '+x.side:'';if(!s)return'Done. '+o.sets+' set'+(o.sets>1?'s':'')+' complete.';
 if(s.p==='work')return'Go: set '+s.set+' of '+o.sets+sd(s)+'.';return'Rest '+(restOf()>=60?mmss(restOf()):restOf()+'s')+'. Next: set '+next.set+' of '+o.sets+sd(next)+'.'}
async function tmNotifyOff(){const LN=capP('LocalNotifications');if(!LN)return;try{const p=await LN.getPending(),ids=((p&&p.notifications)||[]).map(n=>+n.id).filter(TMN_IDS);if(ids.length)await LN.cancel({notifications:ids.map(id=>({id}))})}catch(e){}}
async function tmNotifyOn(){const LN=capP('LocalNotifications');if(!LN||!tm||tm.done||tm.paused!=null)return;
 try{const perm=await LN.checkPermissions();if(perm.display!=='granted')return;const list=[];let t=tm.end;
  for(let i=tm.i+1;i<=tm.steps.length&&list.length<60;i++){const s=tm.steps[i];list.push({id:300+list.length,title:tm.o.n,body:tmAlertTxt(tm.o,s,tm.steps[i+1]),schedule:{at:new Date(t),allowWhileIdle:true}});if(!s)break;t+=(s.p==='rest'?restOf():s.d)*1000}
  await LN.schedule({notifications:list})}catch(e){}}
/* asked once, when the first timer starts, so the alerts can show; a refusal is kept and the timer still works on screen */
async function tmNotifyAsk(){const LN=capP('LocalNotifications');if(!LN||LS.get('wm-tmask',0))return;LS.set('wm-tmask',1);try{const p=await LN.checkPermissions();if(p.display!=='granted'&&p.display!=='denied')await LN.requestPermissions()}catch(e){}}

/* ---------- haptics: the store app taps through the phone's own engine, which also works on iPhone, where the web's vibrate does nothing ---------- */
const HAP={tick:['impact','LIGHT'],step:['impact','MEDIUM'],done:['notification','SUCCESS']};
function haptic(kind,ms){const H=capP('Haptics'),h=HAP[kind]||HAP.tick;if(H){try{h[0]==='impact'?H.impact({style:h[1]}):H.notification({type:h[1]})}catch(e){}return}try{navigator.vibrate&&navigator.vibrate(ms)}catch(e){}}

/* ---------- saving a backup file: the app's own share sheet, so it can go to Files, Drive or email ---------- */
async function nativeSave(name,txt){const FS=capP('Filesystem'),SH=capP('Share');if(!FS||!SH)return null;
 try{const w=await FS.writeFile({path:name,data:txt,directory:'CACHE',encoding:'utf8'});await SH.share({title:'Workout backup',files:[w.uri],dialogTitle:'Save your backup'});return'Saved'}
 catch(e){return null}}

/* ---------- automatic backup (DESIGN.md 4aa.11): in the store app, once a month, a backup file is written to the app's
   Documents folder (Files, On My iPhone, Workout Menu; or Documents on Android). Per phone, not synced; on by default,
   and never while signed in, since the account already holds a copy. The two newest files are kept ---------- */
function abGet(){const a=LS.get('wm-autobk',null)||{};return{on:a.on!==false,at:typeof a.at==='number'?a.at:0}}
const abDue=(a,now)=>a.on&&!signedIn()&&state.hist.filter(e=>!e.sample).length>=1&&(now-a.at)>=30*864e5;
async function autoBackup(force){const FS=capP('Filesystem');if(!FS)return false;const a=abGet(),now=Date.now();if(!force&&!abDue(a,now))return false;
 try{const name='workout-backup-auto-'+ymd()+'.json';await FS.writeFile({path:name,data:JSON.stringify(backupObj()),directory:'DOCUMENTS',encoding:'utf8'});
  LS.set('wm-autobk',{on:a.on,at:now});
  try{const l=await FS.readdir({path:'',directory:'DOCUMENTS'}),old=((l&&l.files)||[]).map(f=>typeof f==='string'?f:f.name).filter(n=>/^workout-backup-auto-\d{4}-\d{2}-\d{2}\.json$/.test(n)).sort().slice(0,-2);
   for(const n of old)await FS.deleteFile({path:n,directory:'DOCUMENTS'})}catch(e){}
  return true}catch(e){return false}}
const abWhere=()=>window.Capacitor&&typeof Capacitor.getPlatform==='function'&&Capacitor.getPlatform()==='android'?'in the Documents folder':'in Files, in the Workout Menu folder';
function abH(){if(!isNative())return'';const a=abGet();return`<div class="r"><span class="m"><span class="t">Monthly backup file</span><span class="s">${!a.on?'Off':signedIn()?'Not needed while signed in: your account keeps a copy':a.at?'Last saved '+esc(shortD(ymd(new Date(a.at))))+', '+abWhere():'Saved once a month '+abWhere()}</span></span><button type="button" class="sw" role="switch" aria-checked="${a.on}" data-abk="${a.on?0:1}" aria-label="Monthly backup file"></button></div>`}

/* ---------- Android back button: close the sheet, else go up the breadcrumb, else to Workouts, else leave the app ---------- */
if(isNative()){const A=capP('App');if(A)A.addListener('backButton',()=>{
 if(!ov.hidden){if(typeof onbLock!=='undefined'&&onbLock)return;closeOv();return}
 const p=active?null:backTo(cur);if(p!=null)location.hash=p;else if(cur&&cur!=='menu')location.hash='menu';else A.minimizeApp()});
 /* a shared workout link opened on the phone (js/sheets.js wkFromLink reads it) */
 const wkOpen=u=>{const m=/#w=([A-Za-z0-9_-]+)/.exec(String(u||''));if(m)location.hash='w='+m[1]};
 if(A){A.addListener('appUrlOpen',e=>wkOpen(e&&e.url));if(typeof A.getLaunchUrl==='function')A.getLaunchUrl().then(r=>wkOpen(r&&r.url)).catch(()=>{})}
 /* the store app is updated by the store; reminders are rescheduled at each launch and when the app goes to the background */
 remSchedule();setTimeout(()=>autoBackup(),3000);document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){remSchedule();tmNotifyOn()}else tmNotifyOff()})}
