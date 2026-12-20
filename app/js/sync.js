/* Workout Menu: sign-in and sync (DESIGN.md 4w).
   Off unless SUPA_URL and SUPA_KEY are set in js/config.js. Signed out, nothing leaves the phone.
   Signed in, the whole state is kept in one row of the app_state table (supabase/schema.sql), readable
   only by its owner. Every save on the phone is also queued for the server. A write names the row
   revision it is based on, so two phones never overwrite each other: the second one merges first. */
const syncOn=()=>!!(typeof SUPA_URL==='string'&&SUPA_URL&&typeof SUPA_KEY==='string'&&SUPA_KEY);
let auth=LS.get('wm-auth',null),syncRev=LS.get('wm-rev',0),syncAt=LS.get('wm-syncat',0),syncMsg='',syncBusy=false,syncAgain=false,syncT=null,syncErr=false,syncBig=false;
const SYNC_EVERY=30000;/* how often the app checks the account while it is on screen */
const SYNC_MAX=4800000;/* the server refuses a row of 5,000,000 bytes or more (supabase/schema.sql) */
const signedIn=()=>syncOn()&&!!(auth&&auth.uid&&auth.rt);
/* Postgres stores jsonb with its keys re-sorted, so the server's copy never matches this phone's as plain text:
   compare with every object's keys sorted, or each sync would write and redraw for nothing */
const canon=v=>JSON.stringify(v,(k,x)=>x&&typeof x==='object'&&!Array.isArray(x)?Object.keys(x).sort().reduce((o,k)=>(o[k]=x[k],o),{}):x);
const sbUrl=p=>SUPA_URL.replace(/\/+$/,'')+p;
function setAuth(a){auth=a;LS.set('wm-auth',a)}
async function sbFetch(p,o,tok){/* the key goes in apikey; Authorization carries the person's token, or a legacy anon key (a JWT). A publishable key is not a token and is never sent as one */
 const h=Object.assign({apikey:SUPA_KEY,'Content-Type':'application/json'},tok?{Authorization:'Bearer '+tok}:/^eyJ/.test(SUPA_KEY)?{Authorization:'Bearer '+SUPA_KEY}:{},(o&&o.headers)||{});
 const ctl=typeof AbortController==='function'?new AbortController():null,tm=ctl?setTimeout(()=>ctl.abort(),15000):0;
 try{return await fetch(sbUrl(p),Object.assign({},o,{headers:h,signal:ctl?ctl.signal:undefined}))}finally{clearTimeout(tm)}}
const authFrom=(j,email)=>({at:j.access_token,rt:j.refresh_token,exp:Date.now()+((j.expires_in||3600)*1000),uid:(j.user&&j.user.id)||(auth&&auth.uid),email:(j.user&&j.user.email)||email||(auth&&auth.email)||''});
/* a fresh access token; a refused refresh token signs out (the data on the phone stays) */
async function sbToken(){if(!signedIn())return null;if(auth.at&&auth.exp-60000>Date.now())return auth.at;
 const r=await sbFetch('/auth/v1/token?grant_type=refresh_token',{method:'POST',body:JSON.stringify({refresh_token:auth.rt})});
 if(r.status===400||r.status===401||r.status===403){setAuth(null);syncMsg='Signed out. Sign in again to sync.';throw new Error('signed out')}
 if(!r.ok)throw new Error('token '+r.status);setAuth(authFrom(await r.json()));return auth.at}
/* Supabase answers a refused request with an error_code; each gets a message that says what to do (DESIGN.md 4w) */
const SI_ERR={email_address_not_authorized:'Sign-in emails cannot be sent to this address yet. The app’s email sender still needs to be set up (STORE.md, step 5).',over_email_send_rate_limit:'Too many codes were asked for. Wait a minute and try again.',over_request_rate_limit:'Too many codes were asked for. Wait a minute and try again.',signup_disabled:'New accounts are turned off for this app.',email_provider_disabled:'Sign-in by email is turned off for this app.',otp_disabled:'Sign-in by email is turned off for this app.',email_address_invalid:'That email address cannot be used. Check it and try again.',validation_failed:'That email address cannot be used. Check it and try again.',otp_expired:'That code has expired or is not right. Go back and ask for a new one.'};
async function siErr(r,dflt,srv){let j={};try{j=await r.json()}catch(e){}const c=j.error_code||j.code||'';return SI_ERR[c]||(r.status===429?SI_ERR.over_email_send_rate_limit:/not authori[sz]ed/i.test(j.msg||j.message||'')?SI_ERR.email_address_not_authorized:r.status>=500&&srv?srv:dflt)}
async function sendCode(email){const r=await sbFetch('/auth/v1/otp',{method:'POST',body:JSON.stringify({email,create_user:true})});return r.ok?'ok':await siErr(r,'The code could not be sent. Check the email address and your connection.','The app could not send the email. Try again later.')}
async function verifyCode(email,code){const r=await sbFetch('/auth/v1/verify',{method:'POST',body:JSON.stringify({type:'email',email,token:code})});if(!r.ok)return await siErr(r,'That code did not work. Check it, or go back and ask for a new one.','The app could not check the code. Try again later.');const j=await r.json();if(!j.access_token||!j.refresh_token)return'That code did not work. Check it, or go back and ask for a new one.';
 siSet(j,email);return true}
function siSet(j,email){setAuth(authFrom(j,email));if(state.rsAt){state.rsAt=0;LS.set('wm-state',state)}/* a Delete all made before signing in was for this phone only: it must not wipe the account */syncRev=0;LS.set('wm-rev',0);syncAt=0;LS.set('wm-syncat',0);syncMsg=''}
async function signOut(){const tok=auth&&auth.at;setAuth(null);syncRev=0;LS.set('wm-rev',0);syncMsg='';try{if(tok)await sbFetch('/auth/v1/logout',{method:'POST'},tok)}catch(e){}}
async function deleteAccount(){const tok=await sbToken();const r=await sbFetch('/rest/v1/rpc/delete_my_account',{method:'POST',body:'{}'},tok);if(!r.ok)return false;setAuth(null);syncRev=0;LS.set('wm-rev',0);syncMsg='';return true}

/* merge what the server holds (d) into this phone's state: workouts, body records, soreness, custom
   workouts and exercises are joined record by record, newest edit wins, deletions travel as tombstones;
   single settings take the server's value. Older data is upgraded first. */
/* records both phones add to or edit (custom workouts, custom exercises): the newer edit time wins; on a tie the server's
   copy wins, except that a deletion is never undone by a copy that was not edited after it (DESIGN.md 4w.6) */
function mergeRec(loc,srv,uOf,delOf){const m=Object.assign({},loc||{});for(const k in srv||{}){const x=srv[k],y=m[k];if(!y){m[k]=x;continue}const ux=uOf(x),uy=uOf(y);if(ux>uy||(ux===uy&&!(delOf(y)&&!delOf(x))))m[k]=x}return m}
const cwU=c=>(c&&c.u)||0,cwDel=c=>!!(c&&c.del),cexU=c=>(Array.isArray(c)&&c[6])||0,cexDel=c=>!!(Array.isArray(c)&&c[5]);
/* period entries are keyed by start day; a deleted entry travels as a tombstone 'per:<start>:<edit time>' in gone */
function perMerge(d){const gz=new Set([...(d.gone||[]),...(state.gone||[])]),m=new Map();for(const x of[...((d.per||{}).log||[]),...((state.per||{}).log||[])]){if(!x||typeof x.s!=='string'||gz.has('per:'+x.s+':'+(x.u||0)))continue;const o=m.get(x.s);if(!o||(x.u||0)>(o.u||0))m.set(x.s,x)}return[...m.values()]}
function mergeRemote(d){d=d||{};if((d.dv||0)<DATA_V)d=wipeData(d);
 /* every field not merged below takes the server's value (gender, appearance, progression steps and so on), so a new phone gets them all;
    after Delete all on another phone (a newer rsAt on the server) the server's wiped copy wins outright, and after
    Delete all on this phone this phone's wiped copy does, so the server's older settings do not come back */
 const base=(d.rsAt||0)>(state.rsAt||0)?Object.assign({},d):(state.rsAt||0)>(d.rsAt||0)?Object.assign({},state):Object.assign({},state,d);
 if((state.rsAt||0)>(d.rsAt||0))d=Object.assign({},d,{hist:[],onb:0,ans:null,plan:[],never:[],target:null,goalAt:0,soreDays:{},soreLog:[],rd:{},sov:{},lvl:{},simple:{},last:{},lastsets:{},lastm:{},wm:{},rxo:{},nt:{},cw:{},cex:{}});
 const gone=new Set((d.gone||[]).concat(state.gone||[]));const seen=new Set((d.hist||[]).map(e=>e.ts)),loc=new Map(state.hist.map(e=>[e.ts,e]));const merged=(d.hist||[]).map(e=>{const l=loc.get(e.ts);return l&&(l.ed||0)>(e.ed||0)?l:e}).concat(state.hist.filter(e=>!seen.has(e.ts))).filter(e=>!gone.has(e.ts));
 const mg=x=>Object.assign({},state[x]||{},d[x]||{});
 return Object.assign(base,{gone:[...gone].slice(-3000),seeded:state.seeded||d.seeded||0,rd:mg('rd'),unit:d.unit||state.unit,rest:d.rest||state.rest,warm:d.warm||state.warm,level:d.level||state.level,sov:mg('sov'),lvl:mg('lvl'),showLv:d.showLv!=null?d.showLv:state.showLv,soreDays:(()=>{const m=Object.assign({},d.soreDays||{});for(const k in state.soreDays||{})if(!m[k]||(state.soreDays[k].u||0)>(m[k].u||0))m[k]=state.soreDays[k];return m})(),sdv:d.sdv||state.sdv,soreLog:(()=>{const m=new Map(),gz=new Set([...(d.gone||[]),...(state.gone||[])]);for(const p of[...(d.soreLog||[]),...(state.soreLog||[])].filter(p=>!gz.has('sore:'+p.id))){const o=m.get(p.id);if(!o||(p.u||0)>(o.u||0))m.set(p.id,p)}return[...m.values()]})(),sore:(d.soreAt||0)>(state.soreAt||0)?d.sore:state.sore,soreAt:Math.max(d.soreAt||0,state.soreAt||0),warmMode:d.warmMode||state.warmMode,noEase:d.noEase!=null?d.noEase:state.noEase,noNew:d.noNew!=null?d.noNew:state.noNew,onb:state.onb||d.onb||0,name:state.name||d.name||'',ans:d.ans||state.ans,plan:(d.plan&&d.plan.length?d.plan:state.plan),simple:mg('simple'),body:(()=>{const m=Object.assign({},d.body||{});for(const k in state.body||{})if(!m[k]||(state.body[k].u||0)>(m[k].u||0))m[k]=state.body[k];return m})(),bodyAsk:d.bodyAsk!=null&&(d.bodyAt||0)>=(state.bodyAt||0)?d.bodyAsk:state.bodyAsk,bodyAt:Math.max(d.bodyAt||0,state.bodyAt||0),bodyNag:(d.bodyNag||'')>(state.bodyNag||'')?d.bodyNag:state.bodyNag,clock:d.clock!=null?d.clock:state.clock,goal:(d.goalAt||0)>(state.goalAt||0)?d.goal:state.goal,goalAt:Math.max(d.goalAt||0,state.goalAt||0),target:d.target||state.target,never:[...new Set([...(state.never||[]),...(d.never||[])])],nt:(()=>{const t=ymd(),a=(state.nt||{})[t]||[],b=(d.nt||{})[t]||[];return a.length||b.length?{[t]:[...new Set([...a,...b])]}:{}})(),hist:merged,last:mg('last'),lastsets:mg('lastsets'),lastm:mg('lastm'),wm:mg('wm'),rxo:mg('rxo'),cw:mergeRec(state.cw,d.cw,cwU,cwDel),cex:mergeRec(state.cex,d.cex,cexU,cexDel),per:(d.per||state.per)?Object.assign({},state.per||{},d.per||{},{log:perMerge(d)}):d.per,rsAt:Math.max(d.rsAt||0,state.rsAt||0),fs:d.fs!=null?d.fs:state.fs})}

const syncTime=()=>syncAt?(ymd(new Date(syncAt))===ymd()?'today at '+new Date(syncAt).toLocaleTimeString(undefined,{hour:'numeric',minute:'2-digit'}):'on '+shortD(ymd(new Date(syncAt)))):'';
function syncLine(){if(!signedIn())return syncMsg||'Sign in with your email';if(syncBig)return'Not synced: your data is larger than an account holds. It is saved on this phone. Save a backup.';if(syncBusy&&!syncAt)return'Syncing';if(syncErr)return'Not synced yet. Saved on this phone.';return syncAt?'Synced '+syncTime():'Not synced yet. Saved on this phone.'}
function footSync(){const el=document.getElementById('sync');if(el)el.textContent=syncLine()}
function syncSoon(ms){if(!signedIn())return;clearTimeout(syncT);syncT=setTimeout(syncNow,ms==null?4000:ms)}
/* pull, merge when another phone wrote since this one last synced, then push against that revision */
async function syncNow(){if(!signedIn())return false;if(syncBusy){syncAgain=true;return false}syncBusy=true;clearTimeout(syncT);syncT=null;let changed=false;
 try{for(let i=0;i<4;i++){const tok=await sbToken(),uid=auth.uid;
  const g=await sbFetch('/rest/v1/app_state?select=data,rev&user_id=eq.'+encodeURIComponent(uid),{method:'GET'},tok);if(!g.ok)throw new Error('read '+g.status);
  const row=(await g.json())[0];
  if(row&&row.rev!==syncRev){const before=canon(state);state=tidyState(mergeRemote(row.data));regCW();if(canon(state)!==before){changed=true;PGC=null;PGM=null;PGB=null;LS.set('wm-state',state)}}
  const body=JSON.parse(JSON.stringify(state));
  syncBig=new Blob([JSON.stringify(body)]).size>=SYNC_MAX;if(syncBig)throw new Error('too large');
  if(row&&canon(row.data)===canon(body)){syncRev=row.rev;break}
  let w;if(!row)w=await sbFetch('/rest/v1/app_state',{method:'POST',headers:{Prefer:'return=representation'},body:JSON.stringify({user_id:uid,data:body,rev:1})},tok);
  else w=await sbFetch('/rest/v1/app_state?user_id=eq.'+encodeURIComponent(uid)+'&rev=eq.'+row.rev,{method:'PATCH',headers:{Prefer:'return=representation'},body:JSON.stringify({data:body,rev:row.rev+1,updated_at:new Date().toISOString()})},tok);
  if(w.status===409)continue;if(!w.ok)throw new Error('write '+w.status);
  const out=await w.json();if(!out.length)continue;syncRev=out[0].rev;break}
  LS.set('wm-rev',syncRev);syncAt=Date.now();LS.set('wm-syncat',syncAt);syncErr=false}
 catch(e){syncErr=true}
 finally{syncBusy=false;footSync();if(changed){applyFs();if(typeof applyTheme==='function')applyTheme();syncRefresh()}if(syncAgain){syncAgain=false;syncSoon(0)}}
 return changed}
/* show merged data, but never under a sheet, a dialog or a field being typed in */
function syncRefresh(){const a=document.activeElement;if(!ov.hidden||(a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)))return;if(typeof refresh==='function')refresh();if(typeof syncUnit==='function')syncUnit();if(typeof remSchedule==='function')remSchedule()}
if(syncOn()){/* while the app is on screen, fetch what another device saved (DESIGN.md 4w.5) */setInterval(()=>{if(signedIn()&&document.visibilityState==='visible'&&!syncBusy&&!syncT&&navigator.onLine!==false)syncNow()},SYNC_EVERY);addEventListener('online',()=>syncSoon(0));document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')syncSoon(0);else if(syncT)syncNow()})}

/* the sign-in sheet: email, then the code from the email (DESIGN.md 4w) */
let siEmail='',siStep=0,siOnb=false,siOnbI=0;
function signInSheet(msg){const e=siStep===1;panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">${e?'Enter the code':'Sign in to sync'}</h2><p class="prx">${e?'We sent a code to '+esc(siEmail)+'. It may take a minute to arrive. Check your spam folder if it does not.':'Your workouts and settings are kept on every phone you sign in on. We email you a code. There is no password.'}</p></div>${siOnb?'':X}</div>`+
 (e?`<p class="lbl">Code from the email</p><input class="fld2" id="sicode" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="10" aria-label="Code from the email">`:`<p class="lbl">Email</p><input class="fld2" id="siemail" type="email" inputmode="email" autocomplete="email" autocapitalize="off" spellcheck="false" aria-label="Email" value="${esc(siEmail)}">`)+
 `<p class="note" id="simsg" role="status"${msg?'':' hidden'}>${esc(msg||'')}</p><div class="sheetb"><button class="btn" type="button" ${e?'data-siverify':'data-sisend'} disabled>${e?'Sign in':'Send code'}</button>${e?'<button class="btn lt2" type="button" data-siback>Use another email</button>':siOnb?'<button class="btn lt2" type="button" data-sionb>'+(siOnbI<0?'Back':'Back to the questions')+'</button>':''}</div>`;
 showOv();const f=document.getElementById(e?'sicode':'siemail'),b=panel.querySelector(e?'[data-siverify]':'[data-sisend]');const ok=()=>{b.disabled=e?!/^\d{6,10}$/.test(f.value.replace(/\s/g,'')):!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value.trim())};f.addEventListener('input',ok);f.addEventListener('keydown',ev=>{if(ev.key==='Enter'&&!b.disabled)b.click()});ok()}
function siNote(t){const n=document.getElementById('simsg');if(n){n.textContent=t;n.hidden=!t}}
async function siSend(){const f=document.getElementById('siemail'),b=panel.querySelector('[data-sisend]');if(!f||!b)return;siEmail=f.value.trim().toLowerCase();b.disabled=true;siNote('Sending');
 let r='fail';try{r=await sendCode(siEmail)}catch(e){}
 if(r==='ok'){siStep=1;signInSheet();const c=document.getElementById('sicode');if(c)c.focus()}else{b.disabled=false;siNote(r==='fail'?'The code could not be sent. Check the email address and your connection.':r)}}
async function siVerify(){const f=document.getElementById('sicode'),b=panel.querySelector('[data-siverify]');if(!f||!b)return;b.disabled=true;siNote('Signing in');
 let ok='That code did not work. Check it, or go back and ask for a new one.';try{ok=await verifyCode(siEmail,f.value.replace(/\s/g,''))}catch(e){ok='The code could not be checked. Check your connection and try again.'}
 if(ok!==true){b.disabled=false;siNote(ok);return}
 siStep=0;const fromOnb=siOnb;siOnb=false;onbLock=false;closeOv(true);undoToast('Signed in. Syncing your data',null);await syncNow();
 siAfter(fromOnb)}
/* after signing in: an account with data skips the questions; a new one goes back to the question it left, answers kept */
function siAfter(fromOnb){if(fromOnb&&firstRun()){onbA=onbA||{};if(!onbA.unit)onbA.unit=state.unit||guessUnit();openOnb(Math.max(0,siOnbI))}else{if(fromOnb||onbLock){onbLock=false;closeOv(true);location.hash='#menu'}refresh()}footSync()}
/* DESIGN.md 4w.13: after Continue with Google, the first name Google gives fills an empty Name (never one already typed or synced) */
function provName(u){const m=(u&&u.user_metadata)||{},n=cleanName(m.given_name||String(m.full_name||m.name||'').trim().split(/\s+/)[0]);if(!n||state.name||(typeof onbA!=='undefined'&&onbA&&onbA.name))return;state.name=n;persist()}
/* a sign-in link (Supabase's default email) lands here as #access_token=… ; read it before the first page is drawn */
function siFromLink(){const h=location.hash.slice(1);if(!syncOn()||!/(^|&)(access_token|error_description)=/.test(h))return false;const q=new URLSearchParams(h);
 try{history.replaceState(history.state,'',location.pathname+location.search)}catch(e){location.hash=''}
 if(!q.get('access_token')||!q.get('refresh_token')){setTimeout(()=>undoToast('That sign-in link did not work. Ask for a code in Account instead.',null),400);return true}
 (async()=>{try{const at=q.get('access_token'),r=await sbFetch('/auth/v1/user',{method:'GET'},at);if(!r.ok)throw new Error('user '+r.status);const u=await r.json();
  siSet({access_token:at,refresh_token:q.get('refresh_token'),expires_in:+q.get('expires_in')||3600,user:u},u.email);undoToast('Signed in. Syncing your data',null);await syncNow();provName(u);siAfter(onbLock)}
  catch(e){undoToast('That sign-in link did not work. Ask for a code in Account instead.',null)}})();return true}
