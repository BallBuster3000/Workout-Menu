/* Workout Menu: the store app (Capacitor) on iPhone and Android (DESIGN.md 4u).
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
/* replace every pending reminder with one weekly notification per chosen day. Returns 'denied' when the phone blocks notifications */
async function remSchedule(){const LN=capP('LocalNotifications');if(!LN)return;
 try{const p=await LN.getPending();if(p&&p.notifications&&p.notifications.length)await LN.cancel({notifications:p.notifications.map(n=>({id:n.id}))});
  if(!rem.on||!rem.days.length)return'ok';
  let perm=await LN.checkPermissions();if(perm.display!=='granted')perm=await LN.requestPermissions();
  if(perm.display!=='granted'){rem.on=false;remSave();return'denied'}
  await LN.schedule({notifications:rem.days.map(d=>({id:100+d,title:'Workout Menu',body:'Time for your workout. Open the app to see what is suggested for today.',schedule:{on:{weekday:d+1,hour:Math.floor(rem.t/60),minute:rem.t%60},allowWhileIdle:true}}))});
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

/* ---------- saving a backup file: the app's own share sheet, so it can go to Files, Drive or email ---------- */
async function nativeSave(name,txt){const FS=capP('Filesystem'),SH=capP('Share');if(!FS||!SH)return null;
 try{const w=await FS.writeFile({path:name,data:txt,directory:'CACHE',encoding:'utf8'});await SH.share({title:'Workout backup',files:[w.uri],dialogTitle:'Save your backup'});return'Saved'}
 catch(e){return null}}

/* ---------- Android back button: close the sheet, else go back a page, else leave the app ---------- */
if(isNative()){const A=capP('App');if(A)A.addListener('backButton',()=>{
 if(!ov.hidden){if(typeof onbLock!=='undefined'&&onbLock)return;closeOv();return}
 if(location.hash&&location.hash!=='#menu'&&location.hash!=='#')history.back();else A.minimizeApp()});
 /* the store app is updated by the store; reminders are rescheduled once at each launch */
 remSchedule()}
