/* Workout Menu: start-up: installed app, offline, screen, first sync. */
/* ---------- installed app: offline, storage, screen (DESIGN.md §4r) ---------- */

if('serviceWorker' in navigator&&/^https:$|^http:$/.test(location.protocol)&&(location.protocol==='https:'||location.hostname==='localhost')&&window.top===window&&!isNative()){
 const hadCtl=!!navigator.serviceWorker.controller;let swReg=null,updWant=false,wasHid=false;
 /* a new version reloads the app once, silently, and never while a workout, sheet, dialog or field is in use (DESIGN.md 4r) */
 updGo=()=>{const a=document.activeElement;if(!updWant||active||!ov.hidden||(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)))return;if(LS.get('wm-upd','')===APP_VER)return;LS.set('wm-upd',APP_VER);updWant=false;location.reload()};
 navigator.serviceWorker.register('sw.js').then(r=>{swReg=r;r.update().catch(()=>{})}).catch(()=>{});
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(!hadCtl)return;updWant=true;updGo()});
 document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){wasHid=true;return}if(swReg)swReg.update().catch(()=>{});if(wasHid){wasHid=false;updGo()}});
 if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{})}
var wakeL=null;
async function syncWake(){try{if(active&&document.visibilityState==='visible'&&'wakeLock' in navigator){if(!wakeL){wakeL=await navigator.wakeLock.request('screen');wakeL.addEventListener('release',()=>{wakeL=null})}}else if(wakeL){await wakeL.release();wakeL=null}}catch(e){wakeL=null}}
document.addEventListener('visibilitychange',syncWake);
var syncDone=false;var onbBack=null;var onbAuto=false;const firstRun=()=>!state.onb&&!state.ans&&!state.hist.length&&!(state.plan&&state.plan.length)&&!active;const doneSync=()=>{syncDone=true;const home=!location.hash||location.hash==='#'||location.hash==='#menu';if(home){skipAnim=true;route()}if(firstRun()&&!onbAuto){onbAuto=true;onbBack=home?null:location.hash.slice(1);onbA={unit:state.unit||guessUnit()};openOnb(onbStart())}};
/* first sync: the page is drawn from this phone's data at once; the server's copy is merged in when it arrives (DESIGN.md 4w).
   The first draw is here, in the same task that opens the first questions, so a new user never sees the menu painted before them. */
syncUnit();route();wkFromLink();siFromLink();doneSync();if(signedIn())syncNow();
