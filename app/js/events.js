/* Workout Menu: Taps, changes and keyboard events. */
/* ---------- events for new features ---------- */
function onbFinish(){const bo=onbA.body||{},ba=onbA.bodyAsk;delete onbA.body;delete onbA.bodyAsk;if(Object.keys(bo).length)bodySave(ymd(),Object.assign({},bo));state.bodyAsk=ba!=null?ba:state.bodyAsk!==false;state.bodyAt=Date.now();const r=buildPlan(onbA);onbA.goal=onbA.goals[0];state.ans=onbA;state.plan=r.plan;state.lvl=state.lvl||{};for(const id in r.simple)state.lvl[id]=Math.max(1,(S[id].lv||2)-1);if(Object.keys(r.simple).length)state.showLv=true;state.level=onbA.level==='new'?'new':'regular';state.goal={main:{strength:'muscle',lean:'lean',lose:'lose',fit:'fit',move:'move',health:'health'}[onbA.goal]||'fit',second:({strength:'muscle',lean:'lean',lose:'lose',fit:'fit',move:'move',health:'health'})[onbA.goals[1]]||null,adj:{}};state.goalAt=Date.now();if(onbA.unit){state.unit=onbA.unit;syncUnit()}if(onbA.sex)state.sex=onbA.sex;else delete state.sex;if(onbA.name!=null)state.name=cleanName(onbA.name);delete onbA.name;state.onb=1;onbLock=false;persist();closeOv(true);{const t=onbBack||'menu';onbBack=null;if(location.hash==='#'+t)refresh();else location.hash=t}wkPending()}
document.addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;const d=b.dataset;
 if(remTap(d))return;
 if(d.fs!==undefined){state.fs=+d.fs;applyFs();persist();refresh();return}
 if(d.warm!==undefined){openRx({warm:1,n:'Warm-up',def:'10 min',cur:state.warm+' min'});return}
 if(d.ars!==undefined){state.autoRest=+d.ars;persist();refresh();return}
 if(d.pf==='restw'){state.restW=Math.min(600,Math.max(15,restW()+ +d.d));persist();refresh();return}
 if(d.pf){if(d.pf==='warm')state.warm=Math.min(60,Math.max(1,state.warm+ +d.d));else state.rest=Math.min(180,Math.max(5,state.rest+ +d.d));persist();refresh();return}
 if(d.more!==undefined){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">More</h2></div>${X}</div><div class="grp ovl ic"><button class="r act" type="button" data-fb>${ico('mail')}<span class="m"><span class="t">Send feedback</span><span class="s">An idea, a problem or a question</span></span></button><a class="r go" href="#about">${ico('about')}<span class="m"><span class="t">About</span><span class="s">Version ${APP_VER} and credits</span></span></a></div>`;showOv();return}
 if(d.fb!==undefined){fbKind=fbKind||'idea';fbSheet();return}
 /* sign-in and sync (DESIGN.md 4w) */
 if(d.signin!==undefined){siStep=0;siOnb=onbLock;siOnbI=onbLock?onbI:0;signInSheet();return}
 if(d.sionb!==undefined){siOnb=false;openOnb(siOnbI);return}
 if(d.sisend!==undefined){siSend();return}
 if(d.siverify!==undefined){siVerify();return}
 if(d.siback!==undefined){siStep=0;signInSheet();return}
 if(d.syncnow!==undefined){syncNow().then(()=>{refresh();undoToast(syncErr?'Not synced. Check your connection':'Synced',null)});footSync();return}
 if(d.signout!==undefined){confirmBox('Sign out?','Your data stays on this phone and in your account. Changes you make while signed out stay on this phone until you sign in again.','Sign out','data-signoutok','Cancel',null,true);return}
 if(d.signoutok!==undefined){closeOv(true);(async()=>{if(syncT)await syncNow();await signOut();refresh();undoToast('Signed out',null)})();return}
 if(d.delacct!==undefined){confirmBox('Delete your account?','Your account and the copy of your data kept with it are deleted. The data on this phone stays, and you can still back it up. This cannot be undone.','Delete account','data-delacctok','Cancel');return}
 if(d.delacctok!==undefined){closeOv(true);deleteAccount().then(ok=>{refresh();undoToast(ok?'Your account was deleted':'Not deleted. Check your connection and try again',null)}).catch(()=>undoToast('Not deleted. Check your connection and try again',null));return}
 if(d.fbk){fbKind=d.fbk;const t=(document.getElementById('fbt')||{}).value||'';fbSheet(t);return}
 if(d.fbsend!==undefined){const t=(document.getElementById('fbt')||{}).value.trim();if(!t)return;const ua=navigator.userAgent,dev=/iPhone/.test(ua)?'iPhone':/iPad/.test(ua)?'iPad':/Android/.test(ua)?'Android':/Mac/.test(ua)?'Mac':/Windows/.test(ua)?'Windows':'Other';const sub='Workout Menu feedback: '+FBK[fbKind];location.href='mailto:'+encodeURIComponent(FEEDBACK_TO).replace('%40','@')+'?subject='+encodeURIComponent(sub)+'&body='+encodeURIComponent(t+'\n\n--\nVersion '+APP_VER+' · '+dev);fbKind=null;closeOv(true);undoToast('Opening your email app',null);return}
 if(d.export!==undefined){panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Back up my data</h2><p class="prx">One file with everything: ${state.hist.length} workout${state.hist.length===1?'':'s'}, body records, plan and settings. Keep it somewhere safe, such as iCloud Drive, Files or email.</p></div>${X}</div><div class="sheetb"><button class="btn" type="button" data-dl>Save backup file</button><button class="btn lt2" type="button" data-copy>Copy as text</button></div>`;showOv();return}
 if(d.csv!==undefined){(async()=>{const r=await saveFile(csvName(),csvRows(),'text/csv');undoToast(r?'Spreadsheet saved':'The file could not be saved here',null)})();return}
 if(d.dl!==undefined){(async()=>{const r=await saveFile(bkName(),JSON.stringify(backupObj()));if(r){state.backupAt=Date.now();persist();b.textContent='Saved';undoToast('Backup saved',null)}else b.textContent='Could not save here. Use Copy as text.'})();return}
 if(d.copy!==undefined){const txt=JSON.stringify(backupObj()),done=()=>{b.textContent='Copied';state.backupAt=Date.now();persist();undoToast('Backup copied. Paste it somewhere safe',null)},old=()=>{const ta=document.createElement('textarea');ta.value=txt;ta.setAttribute('readonly','');ta.className='exp';ta.style.cssText='position:fixed;left:-9999px;top:0;opacity:0';document.body.appendChild(ta);ta.select();let ok=false;try{ok=document.execCommand('copy')}catch(e){}ta.remove();return ok};if(navigator.clipboard)navigator.clipboard.writeText(txt).then(done,()=>{old()?done():b.textContent='Could not copy here. Use Save backup file.'});else old()?done():b.textContent='Could not copy here. Use Save backup file.';return}
 if(d.bknag!==undefined){state.backupNag=ymd();persist();refresh();return}
 if(d.restore!==undefined){pendingRestore=null;panel.innerHTML=`<div class="grab"></div><div class="ph"><div><h2 id="ovt">Restore from a backup</h2><p class="prx">Choose a backup file you saved earlier, or paste its text. You will be asked before anything changes.</p></div>${X}</div><div class="sheetb"><label class="btn" for="rsf">Choose backup file</label><input id="rsf" type="file" accept=".json,application/json,text/plain" hidden></div><textarea class="fld2" id="rst" rows="4" placeholder="Or paste the backup text here" aria-label="Backup text"></textarea><div class="sheetb tight"><button class="btn lt2" type="button" data-rspaste>Use pasted text</button></div><p class="prx" id="rsm" role="status"></p>`;showOv();return}
 if(d.rspaste!==undefined){restoreFrom(document.getElementById('rst').value);return}
 if(d.rsok!==undefined){if(!pendingRestore)return;const next=tidyState(pendingRestore.apply());next.backupAt=pendingRestore.when?Date.parse(pendingRestore.when)||Date.now():Date.now();pendingRestore=null;state=next;persist();LS.set('wm-active',null);closeOv(true);undoToast('Backup restored',null);setTimeout(()=>location.reload(),600);return}
 if(d.reset!==undefined){confirmBox('Delete all your data?',signedIn()?'Every workout, rest day, custom workout, body record, goal, plan and setting will be deleted from this phone, from your account and from every phone you are signed in on. A backup file you saved earlier is not deleted. This cannot be undone.':'Every workout, rest day, custom workout, body record, goal, plan and setting will be deleted from this phone. A backup file you saved earlier is not deleted. This cannot be undone.','Delete everything','data-resetok','Cancel');return}
 if(d.resetok!==undefined){const oc=signedIn(),now=Date.now(),gone=(state.gone||[]).concat(state.hist.map(e=>e.ts),(state.soreLog||[]).map(p=>'sore:'+p.id)),cw={},cex={},body={};if(oc){for(const k in state.cw)cw[k]=Object.assign({},state.cw[k],{del:1,u:now});for(const k in state.cex){const c=(state.cex[k]||[]).slice();c[5]=1;c[6]=now;cex[k]=c}for(const k in state.body)body[k]={del:1,u:now}}state=Object.assign(wipeData(state),{gone:gone.slice(-3000),cw,cex,body,soreLog:[],sore:{},soreDays:{},sdv:1,soreAt:now,rsAt:now,dv:DATA_V});LS.set('wm-active',null);regCW();persist();closeOv(true);refresh();undoToast('All your data was deleted',null);if(firstRun()){onbBack=null;onbA={unit:state.unit||guessUnit()};openOnb(onbStart())}return}
 if(d.rxe){const cur=rxOf(curSid,d.rxe,d.def,d.ssh);openRx({sid:curSid,k:d.rxe,n:d.n,def:d.def,rx0:d.rx0,cur,ld:d.ld==='1',ssh:d.ssh,wonly:d.wonly==='1'});return}
 if(d.wst!=null&&rxCtx){const e=document.getElementById('wv'+d.wst);let v=num(e.value);if(isNaN(v)){const lv=lastIn(rxCtx.k);v=lv!=null?+show(lv):0;if(+d.d<0)v+=wStep(rxCtx.k)}v=Math.max(0,Math.round((v+ +d.d*wStep(rxCtx.k))*100)/100);e.value=v?fmt(v):'';wHint();wFit();return}
 if(d.wps!==undefined&&rxCtx){rxReadW();if(document.getElementById('stA'))rxCtx.cur=rxVal();rxCtx.w.ps=!rxCtx.w.ps;if(!rxCtx.w.ps)rxCtx.w.vals=[rxCtx.w.vals.find(x=>x)||''];openRx(rxCtx);return}
 if(d.wm2&&rxCtx){rxReadW();if(document.getElementById('stA'))rxCtx.cur=rxVal();const from=wmOf(rxCtx.k);if(from!==d.wm2){rxCtx.w.vals=rxCtx.w.vals.map(v=>{const n=num(v);return isNaN(n)?v:fmt(conv(n,from,d.wm2))});state.wm[rxCtx.k]=d.wm2;persist()}openRx(rxCtx);return}
 if(d.drx){const i=+d.drx,[k,rx]=draft.items[i];openRx({di:i,n:exName(k),def:exInfo(k)[3],cur:rx});return}
 if(d.st){if(d.st==='s'){const e=document.getElementById('stS');e.textContent=Math.min(20,Math.max(1,+e.textContent+ +d.d))}else{const e=document.getElementById('stA'),r=bump(e.dataset.raw||e.textContent,+d.d);e.dataset.raw=r;e.textContent=fx(r)}return}
 if(d.rxsave!==undefined){if(!wCheck())return;setRx(rxVal());return}
 if(d.rxreset!==undefined){if(!wCheck())return;setRx(rxCtx.def);return}
 if(d.tm){const sid0=/^#s-/.test(location.hash)?decodeURIComponent(location.hash.slice(3)):'';if(sid0&&S[sid0]&&!(active&&active.sid===sid0)&&editSid!==sid0){tmAsk={tm:d.tm,rx:d.rx,n:d.n,ssh:d.ssh};confirmBox(active?'Start this workout instead?':'Start this workout?',active?sName(active.sid)+' is in progress and will end without saving. '+sName(sid0)+' starts, then the timer for '+d.n+'.':'The workout starts, then the timer for '+d.n+'. Your sets are logged as you go.','Start workout','data-tmgo','Cancel');panel.querySelector('.btn.red').classList.remove('red');return}const o=timedOf(d.rx,d.n,d.ssh);if(o){o.n=d.n;startTimer(o)}return}
 if(d.tmgo!==undefined&&tmAsk){const a=tmAsk;tmAsk=null;closeOv(true);document.getElementById('start').click();const o=timedOf(a.rx,a.n,a.ssh);if(o){o.n=a.n;startTimer(o)}return}
 if(d.tmexp!==undefined&&tm){tm.mini=false;tmShow();return}
 if(d.tmmin!==undefined&&tm){tm.mini=true;tmShow();return}
 if(d.tmx!==undefined){tmClose();return}
 if(d.tmpp!==undefined){if(tm.done){tmClose();return}if(tm.paused!=null){tm.end=Date.now()+tm.paused;tm.paused=null}else tm.paused=tm.end-Date.now();tmDraw();return}
 if(d.tmskip!==undefined){tmGo(tm.i+1);return}
 if(d.tmr){if(tm&&tm.o.rest!=null){tm.o.rest=Math.min(600,Math.max(tm.o.restOnly?15:5,tm.o.rest+ +d.tmr));if(tm.o.restOnly){state.restW=tm.o.rest;persist()}}else{state.rest=Math.min(180,Math.max(5,state.rest+ +d.tmr));persist()}if(tm&&!tm.done&&tm.steps[tm.i].p==='rest'){const delta=+d.tmr*1000;if(tm.paused!=null)tm.paused=Math.max(0,tm.paused+delta);else tm.end+=delta;tm.dur=Math.max(1,tm.dur+ +d.tmr)}tmDraw();return}
 if(d.wmk){state.wm[d.wmk]=d.wmv;openK=d.wmk;persist();refresh();return}
 if(d.psk){const o=wsrc();if(!o)return;const k=d.psk,ns=+d.ns,cur=o.v[k],ls=lastSetsIn(k),was=o.ps&&k in o.ps?o.ps[k]:!!ls;o.ps=o.ps||{};o.ps[k]=!was;
  if(!was&&cur!=null&&!Array.isArray(cur))active.v[k]=Array(ns).fill(cur);else if(was&&Array.isArray(cur)){const a=cur.filter(x=>x>0);if(a.length)active.v[k]=Math.max(...a);else delete active.v[k]}
  openK=k;saveActive();refresh();return}
 if(d.pr){progR=d.pr;refresh();return}
 if(d.revgo!==undefined){location.hash='prog';setTimeout(()=>{const r=document.getElementById('review');if(r)r.scrollIntoView({block:'center'})},350);return}
 if(d.revx){state.revX=d.revx;persist();refresh();return}
 if(d.revlv){const id=d.revlv,lv=curLv(id);state.lvl=Object.assign({},state.lvl,{[id]:Math.min(3,(lv||S[id].lv||2)+1)});state.showLv=true;persist();location.hash='s-'+id;return}
 if(d.revlib){libQ='';location.hash='lib-x-'+libSlug(d.revlib);return}
 if(d.exg!==undefined){const g=Object.keys(KINDN).find(x=>KINDN[x]===d.exg)||'';exKind=Object.assign({},exKind,{g});refresh();return}
 if(d.la){libA=d.la;document.querySelectorAll('[data-la]').forEach(x=>x.setAttribute('aria-pressed',x===b));document.getElementById('libl').innerHTML=libList();chipInView(b);return}
 if(d.pa){pick.a=d.pa;document.querySelectorAll('[data-pa]').forEach(x=>x.setAttribute('aria-pressed',x===b));document.getElementById('pl').innerHTML=pkRows();return}
 if(d.pk&&pick.mode==='dswap'&&active){const orig=pick.at,t=ymd(),o=state.dsw&&state.dsw[t]?state.dsw:{[t]:{}},m=o[t][active.sid]=Object.assign({},o[t][active.sid]);if(d.pk===orig)delete m[orig];else m[orig]=d.pk;state.dsw=o;persist();closeOv(true);refresh();undoToast(d.pk===orig?'Back to '+exName(orig):'Swapped in '+exName(d.pk)+' for today',null);return}
 if(d.pk&&pick.mode==='swap'){sessEdit(it=>{const[i,j]=pick.at;const box=j<0?it:it[i].items,ix=j<0?i:j,old=box[ix];box[ix]=[d.pk,exName(d.pk),exInfo(d.pk)[3],ldOf(d.pk)?1:0];});closeOv(true);refresh();return}
 if(d.pk){const i=pick.sel.indexOf(d.pk);if(i<0)pick.sel.push(d.pk);else pick.sel.splice(i,1);b.setAttribute('aria-pressed',i<0);document.getElementById('pkb').textContent=pkBtn();return}
 if(d.pkadd!==undefined&&pick.mode==='hist'){const e=curEntry();if(!e||!pick.sel.length)return;e.x=e.x||[];for(const k of pick.sel)if(!e.x.some(y=>y[0]===k))e.x.push([k,exName(k),exInfo(k)[3],ldOf(k)?1:0]);entryTouch(e);closeOv(true);refresh();return}
 if(d.pkadd!==undefined&&pick.mode==='sess'){if(!pick.sel.length)return;sessEdit(it=>{for(const k of pick.sel)it.push([k,exName(k),exInfo(k)[3],ldOf(k)?1:0])});closeOv(true);refresh();return}
 if(d.pkadd!==undefined){if(!pick.sel.length)return;for(const k of pick.sel)draft.items.push([k,exInfo(k)[3]]);closeOv(true);refresh();return}
 if(d.pick!==undefined){openPick();return}
 if(d.sug!==undefined){openSug();return}
 if(d.sa){const i=sug.areas.indexOf(d.sa);if(i<0)sug.areas.push(d.sa);else sug.areas.splice(i,1);b.setAttribute('aria-pressed',i<0);return}
 if(d.se){sug.eq=d.se;b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));return}
 if(d.sn){sug.n=+d.sn;b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));return}
 if(d.sugo!==undefined){if(!sug.areas.length){openSug('Pick at least one body area.');return}const ks=suggest();if(!ks.length){openSug('Nothing matches that equipment. Try another option.');return}
  draft.items=ks.map(k=>[k,META[k][3]]);const nm=document.getElementById('dname');if(nm&&!nm.value.trim())draft.t=sug.areas.join(' and ');else if(nm)draft.t=nm.value;closeOv(true);refresh();return}
 if(d.dup){const i=+d.dup;if(i>0){const it=draft.items.splice(i,1)[0];draft.items.splice(i-1,0,it);refresh()}return}
 if(d.drm){const i=+d.drm;confirmBox('Remove this exercise?',exName(draft.items[i][0])+' will be taken out of this workout. You can add it again from the library.','Remove',`data-drmok="${i}"`);return}
 if(d.drmok){const nm=exName(draft.items[+d.drmok][0]);draft.items.splice(+d.drmok,1);closeOv(true);refresh();undoToast('Removed '+nm,null);return}
 if(b.id==='dsave'){saveDraft();return}
 if(d.newex!==undefined){nex={a:'Legs',l:'',m:[]};openNewEx();return}
 if(d.nemu){const m=nex.m=(nex.m||[]).includes(d.nemu)?nex.m.filter(x=>x!==d.nemu):(nex.m||[]).concat(d.nemu);b.setAttribute('aria-pressed',m.includes(d.nemu));return}
 if(d.nea){nex.a=d.nea;b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));return}
 if(d.nel!==undefined){nex.l=d.nel;b.parentNode.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));return}
 if(d.pknew!==undefined){nexRet={mode:pick.mode,at:pick.at,sel:pick.sel.slice()};const q=pick.q.trim();openNewEx();const f=document.getElementById('nen');if(f&&q){f.value=q.charAt(0).toUpperCase()+q.slice(1)}nexInit=nexSnap();return}
 if(d.nesave!==undefined){const n=document.getElementById('nen').value.trim();if(!n){openNewEx('Give the exercise a name.');return}
  const rx=document.getElementById('ner').value.trim()||'3x10',cues=document.getElementById('nec').value.split('\n').map(s=>s.trim()).filter(Boolean);
  const nk='x-'+Date.now();state.cex[nk]=[n,nex.a,nex.l,rx,cues,0,Date.now(),(nex.m||[]).slice()];persist();if(nexRet){const r=nexRet;nexRet=null;openPick(r.mode,r.at);pick.q=n;pick.sel=r.mode==='swap'||r.mode==='dswap'?[]:r.sel.concat(nk);const pq=document.getElementById('pq');if(pq)pq.value=n;document.getElementById('pl').innerHTML=pkRows();const pb=document.getElementById('pkb');if(pb)pb.textContent=pkBtn();undoToast('Added “'+n+'” to the library',null);return}closeOv(true);if(/^#lib/.test(location.hash))refresh();return}
 if(d.abk!==undefined){const a=abGet();LS.set('wm-autobk',{on:d.abk==='1',at:a.at});refresh();if(d.abk==='1')autoBackup().then(ok=>{if(ok){refresh();undoToast('Backup file saved in Files',null)}});return}
 if(d.delw){confirmBox('Delete this workout?',(state.cw[d.delw]||{}).t+'. Past history stays. This cannot be undone.','Delete workout',`data-delwok="${d.delw}"`);return}
 if(d.delwok){replaceNav=true;const sid='c-'+d.delwok,dn=state.cw[d.delwok].t,p=S[sid]?sUp(sid):'menu';state.cw[d.delwok].del=1;state.cw[d.delwok].u=Date.now();regCW();persist();closeOv(true);if(location.hash==='#'+p)refresh();else location.hash=p;undoToast('Deleted '+dn,null);return}
 if(d.seedno!==undefined){state.seeded=1;persist();refresh();return}
 if(d.seedyes!==undefined){seedHistory();refresh();return}
 if(d.lvx){const id=location.hash.slice(3);state.lvl=state.lvl||{};state.lvl[id]=+d.lvx;persist();refresh();return}
 if(d.usenx!==undefined){const nx=rxCtx&&rxCtx.nx,e=document.getElementById('stA');if(nx&&e){const p=splitRx(nx.rx);e.dataset.raw=p.a;e.textContent=fx(p.a);const sS=document.getElementById('stS');if(sS&&p.s!=null)sS.textContent=p.s}return}
 if(d.dswap){const t=ymd(),o=state.dsw&&state.dsw[t]?state.dsw:{[t]:{}};o[t][curSid]=Object.assign(o[t][curSid]||{},{[d.dswap]:d.to});state.dsw=o;persist();refresh();return}
 if(d.dsundo){const m=dswToday()[curSid];if(m){delete m[d.dsundo];persist()}refresh();return}
 if(d.effv){if(active){active.eff=+d.effv;saveActive()}document.querySelectorAll('[data-effv]').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));return}
 if(d.restday){if(restBlock(d.restday))return;state.rd=state.rd||{};state.rd[d.restday]=1;persist();refresh();return}
 if(d.sore!==undefined){openSore(d.sore||null);return}
 if(d.again!==undefined||d.againx!==undefined){const w=b.closest('.agw');const open=d.againx!==undefined?false:!(w&&w.classList.contains('open'));state.again=open?ymd():null;persist();if(!w){refresh();return}w.classList.toggle('open',open);const t=w.querySelector('[data-again]');t.setAttribute('aria-expanded',open);const L=t.querySelector('.agl');L.classList.add('sw');setTimeout(()=>{L.textContent=open?'Another workout today':'Add another workout today';L.classList.remove('sw')},160);w.querySelector('.agp').inert=!open;if(open)setTimeout(()=>{const r=w.getBoundingClientRect();if(r.bottom>innerHeight-90)scrollBy({top:Math.min(r.bottom-innerHeight+110,r.top-70),behavior:'smooth'})},360);return}
 
 if(d.addw){openAddW(d.addw);return}
 if(d.addws){const ds=d.d,base=new Date(ds+'T12:00').getTime();let ts=base;while(state.hist.some(e=>e.ts===ts))ts++;state.hist.push({ts,d:ds,s:d.addws,ed:Date.now()});persist();closeOv(true);hEdit=String(ts);location.hash='h-'+ts;return}
 if(d.srdel){const p=sorePeriods().find(x=>x.id===d.srdel);if(p){for(let x=p.start;x<=p.until;x=addD(x,1)){const r=Object.assign({},soreDay(x));if(p.area in r){delete r[p.area];state.soreDays[x]={a:r,u:Date.now()}}}const nx=addD(p.until,1);if(nx<=ymd()&&!sdRec(nx)){/* keep following days as they were */}persist()}refresh();return}
  if(d.sorek){const k=d.sorek,c=k in soreDraft?(soreDraft[k]||0)+1:0;if(c>2)delete soreDraft[k];else soreDraft[k]=c;b.outerHTML=soreChip(k,c>2?null:c);const nb=panel.querySelector('[data-sorek="'+k+'"]');if(nb)nb.focus();return}
 if(d.sorex!==undefined){soreMore=!soreMore;const y=panel.scrollTop;openSore(soreDate,true);panel.scrollTop=y;return}
 if(d.soreok!==undefined){const rec={};for(const a in soreDraft)if(SORE[a])rec[a]=soreDraft[a]||0;setSoreDay(soreDate||ymd(),rec);state.soreAt=Date.now();closeOv(true);refresh();return}
 if(d.soreclr!==undefined){confirmBox('Remove soreness?','The soreness recorded for this day will be removed. This cannot be undone.','Remove','data-soreclrok');return}
 if(d.soreclrok!==undefined){setSoreDay(soreDate||ymd(),{});state.soreAt=Date.now();closeOv(true);refresh();undoToast('Soreness removed',null);return}
 if(d.hedit){hEdit=d.hedit;refresh();return}
 if(d.hdone!==undefined){hEdit=null;refresh();return}
 if(d.he){const e=curEntry();if(!e)return;const x=d.x?(e.x||[]).find(y=>y[0]===d.he):null;openRx({he:hEdit,k:d.he,n:d.n,def:d.def,cur:x?x[2]:(e.rx&&e.rx[d.he])||d.def,ld:!!d.ld,x:!!d.x});return}
 if(d.hrm&&!b.closest('.confirm')){confirmBox('Remove this exercise?',exName(d.hrm)+' will be taken out of this logged workout. This cannot be undone.','Remove',`data-hrm="${d.hrm}"${d.x?' data-x="1"':''}`);return}
 if(d.hrm){closeOv(true);const e=curEntry();if(!e)return;const k=d.hrm;undoToast('Removed '+exName(k),null);if(d.x)e.x=(e.x||[]).filter(y=>y[0]!==k);else(e.skip=e.skip||{})[k]=true;if(e.w)delete e.w[k];if(e.ws)delete e.ws[k];entryTouch(e,k);refresh();return}
 if(d.hrs){const e=curEntry();if(!e||!e.skip)return;delete e.skip[d.hrs];entryTouch(e);refresh();return}
 if(d.hadd){openPick('hist');return}
 if(d.hcd){const e=curEntry();if(!e)return;e.cd=d.hcd==='1';entryTouch(e);refresh();return}
 if(d.disc!==undefined){discOff+=2;refresh();return}
 if(d.nnew){state.noNew=d.nnew==='0';persist();refresh();return}
 if(d.wmode){state.warmMode=d.wmode;persist();refresh();return}
 if(d.ease){state.noEase=d.ease==='0';persist();refresh();return}
 if(d.pl){const P=(state.plan||[]).filter(id=>S[id]);state.plan=P.includes(d.pl)?P.filter(x=>x!==d.pl):P.concat(d.pl);persist();if(document.getElementById('pll')&&!ov.hidden){const y=panel.scrollTop;document.getElementById('pll').innerHTML=plAddList();panel.querySelector('.prx').textContent=goalOn()?planIds().length+' favourites. They get first pick within their type.':planIds().length+' in your plan.';planDirty=true;panel.scrollTop=y;return}const o=[...document.querySelectorAll('details.pld')].map(x=>x.open);refresh();document.querySelectorAll('details.pld').forEach((x,i)=>{if(o[i])x.open=true});return}
 if(d.plu){const P=(state.plan||[]).filter(id=>S[id]),i=P.indexOf(d.plu);if(i>0){[P[i-1],P[i]]=[P[i],P[i-1]];state.plan=P;persist();refresh()}return}
 if(d.plclr!==undefined){confirmBox('Clear your plan?','Your favourite workouts will be removed. This cannot be undone.','Clear plan','data-plclrok');return}
 if(d.plclrok!==undefined){state.plan=[];persist();closeOv(true);refresh();undoToast('Plan cleared',null);return}
 if(d.slv){state.showLv=d.slv==='1';persist();refresh();return}
 if(b.hasAttribute('data-bopen')){openBody();return}
 if(d.bed){openBody(d.bed);return}
 if(b.hasAttribute('data-bsave')){state.body=state.body||{};if(bodyHints())return;let o=bodyRead(),nd=(document.getElementById('bd')||{}).value||bodyDate;if(!Object.keys(o).length){document.getElementById('berr').hidden=false;return}if(nd!==bodyDate&&state.body[bodyDate])state.body[bodyDate]={del:1,u:Date.now()};const pr=state.body[nd];if(pr&&!pr.del&&nd!==bodyDate)o=Object.assign({},pr,o);bodySave(nd,o);if(state.bodyAsk==null){state.bodyAsk=true;state.bodyAt=Date.now()}persist();closeOv();refresh();return}
 if(b.hasAttribute('data-bdel')){confirmBox('Delete this entry?','The measurements for '+dayLc(fmtDay(bodyDate))+' will be deleted. This cannot be undone.','Delete entry','data-bdelok');return}
 if(b.hasAttribute('data-bdelok')){state.body=state.body||{};state.body[bodyDate]={del:1,u:Date.now()};persist();closeOv();refresh();undoToast('Deleted the measurements',null);return}
 if(b.hasAttribute('data-bnag')){state.bodyNag=ymd();persist();refresh();return}
 if(d.bask){state.bodyAsk=d.bask==='1';state.bodyAt=Date.now();persist();refresh();return}
 if(b.hasAttribute('data-obask')){const on=b.getAttribute('aria-checked')!=='true';b.setAttribute('aria-checked',on?'true':'false');onbA.bodyAsk=on;return}
 if(d.sg){openSg(d.sg);return}
 if(d.sgsw){openSgSw(d.sgsw);return}
 if(d.sgnt||d.sgto){const id=d.sgnt||d.sgfrom,t=ymd();state.nt={[t]:[...new Set([...hidT(),id])]};persist();closeOv(true);if(d.sgto)location.hash='s-'+d.sgto;else refresh();return}
 if(d.ntu!==undefined){state.nt={};persist();refresh();return}
 if(d.sgnv){state.never=[...new Set([...(state.never||[]),d.sgnv])];persist();closeOv(true);refresh();return}
 if(d.unnv){state.never=(state.never||[]).filter(x=>x!==d.unnv);persist();refresh();return}
 if(d.sgplan){const P=planIds();state.plan=P.includes(d.sgplan)?P.filter(x=>x!==d.sgplan):P.concat(d.sgplan);persist();refresh();openSg(d.sgplan);return}
 if(d.goal!==undefined){openGoal();return}
 if(d.gm){gDraft.main=d.gm;if(gDraft.second===d.gm)gDraft.second=null;gDraft.adj={};const y=panel.scrollTop;goalSheet();panel.scrollTop=y;return}
 if(d.gs){gDraft.second=d.gs==='none'?null:d.gs;gDraft.adj={};const y=panel.scrollTop;goalSheet();panel.scrollTop=y;return}
 if(d.gadj){const k=d.gadj,v=+d.v,M=gMix(gDraft);if(M[k]+v<0||M[k]+v>P_TYPE||(v>0&&TYO.reduce((t,x)=>t+M[x],0)>=P_WEEK))return;gDraft.adj=gDraft.adj||{};gDraft.adj[k]=(gDraft.adj[k]||0)+v;const y=panel.scrollTop;goalSheet();panel.scrollTop=y;return}
 if(d.gsave!==undefined){state.goal=gDraft;state.goalAt=Date.now();persist();closeOv();refresh();return}
 if(d.pledit!==undefined){planEd=!planEd;refresh();return}
 if(d.plexp!==undefined){planOpen=!planOpen;refresh();return}
 if(d.pladd!==undefined){plQ='';openPlanAdd();return}
 if(d.tgt){state.target=Math.min(14,Math.max(1,target()+ +d.tgt));persist();refresh();return}
 if(d.progall!==undefined){progAll=d.progall!=='0';const y=scrollY;refresh();scrollTo(0,y);return}
 if(d.soremore!==undefined){soreN=1e9;const y=scrollY;refresh();scrollTo(0,y);return}
 if(d.hmo!==undefined){const k=d.hmo,y=scrollY;hOpen[k]=!(k in hOpen?hOpen[k]:b.getAttribute('aria-expanded')==='true');refresh();scrollTo(0,y);return}
 if(d.hmore!==undefined){histN+=120;const y=scrollY;refresh();scrollTo(0,y);return}
 if(d.anok!==undefined){delete state.autoNote;persist();refresh();return}
 if(d.grad){if(d.grad==='1'){state.level='regular';if(state.ans&&state.ans.level==='new')state.ans.level='some';state.simple={};for(const k in state.lvl||{})if(S[k]&&state.lvl[k]<S[k].lv)delete state.lvl[k]}else state.gradNag=ymd();persist();refresh();return}
 if(d.tipx){state.tips=Object.assign({},state.tips,{[d.tipx]:1});persist();const t=b.closest('.tip1');t.classList.add('out');setTimeout(()=>t.remove(),260);return}
 if(d.tipsr!==undefined){state.tips={};persist();refresh();undoToast('Done. Tips will show again',null);return}
 if(d.sall){state.showAll=d.sall==='1';persist();refresh();return}
 if(d.blk!==undefined){state.blk=+d.blk;persist();refresh();return}
 if(d.dlgo!==undefined){state.dlUntil=addD(ymd(),6);state.blkAt=pgMon(addD(ymd(),7));delete state.dlNo;persist();refresh();return}
 if(d.dlno!==undefined){state.dlNo=ymd();persist();refresh();return}
 if(d.pgreset){confirmBox('Restart progression?','Targets for '+exName(d.pgreset)+' start again from your next workout. Your history stays.','Restart','data-pgresetok="'+d.pgreset+'"','Cancel',null,true);return}
 if(d.pgresetok){state.pgReset=Object.assign({},state.pgReset,{[d.pgresetok]:addD(ymd(),1)});persist();closeOv(true);refresh();return}
 if(d.hu){const o=bodyRead(),g=panel.querySelector('.bodyf');if(g){const w=document.getElementById('bw'),wv=w?w.value:'';state.hcm=d.hu==='cm';persist();const tmp=document.createElement('div');tmp.innerHTML=bodyFields({w:0},o.h||0);g.replaceWith(tmp.firstElementChild);const w2=document.getElementById('bw');if(w2)w2.value=wv;bodyHints()}return}
 if(d.pert!==undefined){state.per=state.per||{log:[]};state.per.on=d.pert==='1';persist();refresh();return}
 if(d.perlen!==undefined){state.per=state.per||{log:[]};state.per.len=Math.min(10,Math.max(2,perLen()+ +d.d));persist();refresh();return}
 if(d.per!==undefined){openPer();return}
 if(d.pergentle!==undefined){state.per.gentle=d.pergentle==='1'?ymd():null;persist();refresh();return}
 if(d.perend!==undefined){const t=ymd();for(const x of state.per.log||[])if(x.s<=t&&t<=(x.e||addD(x.s,perLen()-1))){x.e=t;x.u=Date.now()}persist();refresh();return}
 if(d.perdel!==undefined){state.gone=(state.gone||[]).concat((state.per.log||[]).filter(x=>x.s===d.perdel).map(x=>'per:'+x.s+':'+(x.u||0))).slice(-3000);state.per.log=(state.per.log||[]).filter(x=>x.s!==d.perdel);persist();openPer();refresh();return}
 if(b.hasAttribute('data-persave')){const sv=document.getElementById('pds').value,ev2=document.getElementById('pde').value;if(!sv||(ev2&&ev2<sv)){document.getElementById('perr').hidden=false;return}state.per=state.per||{log:[]};state.per.log=(state.per.log||[]).filter(x=>x.s!==sv).concat(ev2?{s:sv,e:ev2,u:Date.now()}:{s:sv,u:Date.now()});persist();closeOv();refresh();return}
 if(d.prog!==undefined){state.noProg=d.prog==='0';persist();refresh();return}
 if(d.small!==undefined){state.small=d.small==='1';persist();refresh();return}
 if(d.pgs){const u=state.unit,cur=pgSteps(),inc=u==='kg'?.5:1,v=Math.min(u==='kg'?25:50,Math.max(inc,Math.round((cur[d.pgs]+ +d.d*inc)/inc)*inc));state.steps=Object.assign({},cur,{u,[d.pgs]:v});persist();refresh();return}
 if(d.sck){const q=soreAsk();if(q)setSoreDay(ymd(),d.sck==='same'?Object.assign({},q.r):{});refresh();return}
 if(d.clk){state.clock=d.clk==='1';persist();refresh();liveTick();return}
 if(d.chk){state.chk=d.chk==='1'?1:0;persist();refresh();return}
 if(d.sdn!==undefined&&active){const i=+d.sdn;active.dn=active.dn||{};const on=!active.dn[i];if(on)active.dn[i]=1;else delete active.dn[i];saveActive();refresh();
  if(on)goNext(document.querySelector('#app .ex .ssr[data-gi="'+i+'"]'));else refocus('[data-sdn="'+i+'"]');return}
 /* sets finish in order: the button always finishes the next one (DESIGN.md 4ad) */
 if(d.xset&&active){const k=d.xset,x=liveOne(k);if(!x)return;const N=setCnt(rxOf(active.sid,k,x[2])),n0=sdN(k,N);if(n0>=N)return;const n1=n0+1;active.sd=isObj(active.sd)?active.sd:{};active.sd[k]=Array.from({length:N},(_,i)=>i<n1?1:0);saveActive();refresh();
  if(n1>=N)goNext(liveRow(k));else{restAfterSet(x[1]+', set '+(n1+1)+' of '+N);refocus('[data-xset="'+CSS.escape(k)+'"]')}return}
 if(d.xund&&active){const k=d.xund,x=liveOne(k);if(!x)return;const N=setCnt(rxOf(active.sid,k,x[2])),n0=sdN(k,N);if(n0<1)return;active.sd=isObj(active.sd)?active.sd:{};if(n0>1)active.sd[k]=Array.from({length:N},(_,i)=>i<n0-1?1:0);else delete active.sd[k];saveActive();refresh();refocus('[data-xset="'+CSS.escape(k)+'"]');return}
 if(d.xrest&&active){const k=d.xrest,x=liveOne(k);if(!x)return;const N=setCnt(rxOf(active.sid,k,x[2])),n0=sdN(k,N);restNow(n0>0&&n0<N?x[1]+', set '+(n0+1)+' of '+N:'');return}
 if(d.lvl){state.level=d.lvl;persist();refresh();return}
 if(d.pref){openPref(d.pref);return}
 if(d.prefsave!==undefined){prefSave();return}
 const rr=()=>{const c=panel.querySelector('.obs'),y=c?c.scrollTop:panel.scrollTop;prefQ?openPref():openOnb(onbI);const n=panel.querySelector('.obs');if(n)n.scrollTop=y;else panel.scrollTop=y};
 if(d.og||d.ou){if(d.og)onbA.sex=onbA.sex===d.og?undefined:d.og;else{onbA.unit=d.ou;if(!prefQ&&state.unit!==d.ou){state.unit=d.ou;persist()}}if(onbA.sex==null)delete onbA.sex;rr();return}
 if(d.oa){const q=prefQ||onbList()[onbI];if(q.multi){let v=onbA[q.k]||[];if(d.oa==='none')v=v.includes('none')?[]:['none'];else{v=v.filter(x=>x!=='none');v=v.includes(d.oa)?v.filter(x=>x!==d.oa):v.concat(d.oa);if(q.max&&v.length>q.max)v=v.slice(-q.max)}onbA[q.k]=v}else{onbA[q.k]=d.oa;if(q.theme){state.theme=d.oa;applyTheme();persist()}}rr();return}
 if(d.ob){openOnb(Math.max(onbStart(),onbI+ +d.ob));return}
 if(d.oauth){oauthGo(d.oauth);return}
 if(d.obdone!==undefined){onbFinish();return}
 if(d.logw){const k=d.logw;if(!active){openPre=k;openK=k;refresh()}const e=document.querySelector(`input[data-w="${k}"]`);if(e){e.scrollIntoView({block:'center'});e.focus()}return}
 if(d.edit!==undefined){editSid=curSid;refresh();return}
 if(d.edone!==undefined){editSid=null;refresh();return}
 if(d.rmv){const sid=editSid||curSid,[i,j]=d.rmv.split('.').map(Number),its=S[sid].items,cnt=its.reduce((a,x)=>a+(x.ss?x.items.length:1),0);if(cnt<=1){undoToast('A workout needs at least one exercise',null);return}const nm=(j<0?its[i]:its[i].items[j])[1];confirmBox('Remove this exercise?',nm+' will be taken out of this workout. Reset to original brings it back.','Remove',`data-rmvok="${d.rmv}"`);return}
 if(d.rmvok){closeOv(true);d.rmv=d.rmvok;const sid=editSid||curSid,[i,j]=d.rmv.split('.').map(Number),its=S[sid].items,cnt=its.reduce((a,x)=>a+(x.ss?x.items.length:1),0);if(cnt<=1)return;const nm=(j<0?its[i]:its[i].items[j])[1];sessEdit(it=>{if(j<0)it.splice(i,1);else it[i].items.splice(j,1)});refresh();undoToast('Removed '+nm,null);return}
 if(d.swp){openPick('swap',d.swp.split('.').map(Number));return}
 if(d.lswp&&active){openPick('dswap',d.lswp);return}
 if(d.lrm&&active){const sk=active.skip||{},vis=itemsOf(active.sid,curLv(active.sid)).flatMap(it=>it.ss?it.items:[it]).filter(x=>!sk[x[0]]);if(vis.length<=1){closeOv(true);undoToast('A workout needs at least one exercise',null);return}const k=d.lrm;active.skip=Object.assign({},sk,{[k]:1});saveActive();closeOv(true);refresh();undoToast('Removed '+exName(k)+' for today',()=>{if(active&&active.skip){delete active.skip[k];saveActive();refresh()}});return}
 if(d.lrs&&active&&active.skip){delete active.skip[d.lrs];saveActive();refresh();return}
 if(d.ssr!==undefined){openRounds(+d.ssr);return}
 if(d.wshare){wkShare(d.wshare);return}
 if(b.hasAttribute('data-impok')){wkAdd();return}
 if(b.hasAttribute('data-impcp')){wkCopy();return}
 if(b.hasAttribute('data-wpaste')){openPasteW();return}
 if(b.hasAttribute('data-wpgo')){wkPaste();return}
 if(d.rdd){rdN=Math.max(1,Math.min(8,rdN+ +d.rdd));const el=document.getElementById('rdN');if(el)el.textContent=rdN;return}
 if(b.hasAttribute('data-rdsave')){const n=rdN,i=rdI;sessEdit(it=>{if(it[i]&&it[i].ss)it[i].ss=ssSetN(it[i].ss,n)});closeOv(true);refresh();return}
 if(d.addx!==undefined){openPick('sess');return}
 if(d.resetx!==undefined){confirmBox('Reset this workout?','The exercises go back to the original list. Your history stays.','Reset','data-resetxok','Cancel');return}
 if(d.resetxok!==undefined){const sid=editSid||curSid;delete state.sov[sid];if(S[sid]._base)S[sid].items=S[sid]._base;applyOv();persist();closeOv(true);refresh();return}
 if(d.newin){presetSec=d.newin;draft=null;location.hash='build';return}
 if(d.leaveok!==undefined){const t=leaveTo||'lib';leaveTo=null;draft=null;closeOv(true);if(location.hash==='#'+t)route();else location.hash=t;return}
 if(d.bdisc!==undefined){bodyStash=null;closeOv(true);return}
 if(d.bkeep!==undefined){const st=bodyStash,bi=bodyInit;bodyStash=null;if(st){openBody(st.bd||bodyDate);for(const k in st.v){const e=document.getElementById(k);if(e)e.value=st.v[k]}bodyInit=bi}return}
 if(d.sdisc!==undefined){closeOv(true);return}
 if(d.skeep!==undefined){openSore(soreDate,true);return}
 if(d.fbdisc!==undefined){fbKind=null;fbStash='';closeOv(true);return}
 if(d.fbkeep!==undefined){fbSheet(fbStash);return}
 if(d.gdisc!==undefined){closeOv(true);return}
 if(d.gkeep!==undefined){goalSheet();return}
 if(d.nexkeep!==undefined){const k=nexStash;nexStash=null;openNewEx(null,k);return}
 if(d.nexdisc!==undefined){nexStash=null;const r=nexRet;closeOv(true);if(r){openPick(r.mode,r.at);pick.sel=r.sel||[];const pb=document.getElementById('pkb');if(pb)pb.textContent=pkBtn();document.getElementById('pl').innerHTML=pkRows()}return}
 if(d.opensec!==undefined){openSec();return}
 if(d.cpopen!==undefined){openCopy();return}
 if(d.cpw){if(draft)doCopy(d.cpw);return}
 if(d.sec){draft.sec=d.sec;closeOv(true);refresh();return}
 if(d.cmt!==undefined){calM=null;refresh();return}
 if(d.cm){const m=calM||[new Date().getFullYear(),new Date().getMonth()];const dt=new Date(m[0],m[1]+ +d.cm,1);calM=[dt.getFullYear(),dt.getMonth()];refresh();return}
 if(d.day){openDay(d.day);return}
 if(d.wday){const ds=d.wday;location.hash='cal';setTimeout(()=>openDay(ds),60);return}
 if(d.rdt){if(!state.rd[d.rdt]&&restBlock(d.rdt))return;if(state.rd[d.rdt]){confirmBox('Remove this rest day?','The day will no longer be marked as a rest day. This cannot be undone.','Remove rest day',`data-rdtok="${d.rdt}"`);return}state.rd[d.rdt]=1;persist();closeOv(true);refresh();return}
 if(d.rdtok){delete state.rd[d.rdtok];persist();closeOv(true);refresh();undoToast('Rest day removed',null);return}
 if(d.cs!==undefined){confirmBox('Remove sample history?','This deletes the sample workouts and rest days. Anything you logged yourself stays.','Remove sample history','data-csok','Cancel');return}
 if(d.csok!==undefined){clearSample();closeOv(true);refresh();undoToast('Sample history removed',null);return}
 if(d.delx){confirmBox('Delete this exercise?',exName(d.delx)+' will be removed from the library. Past history stays. This cannot be undone.','Delete exercise',`data-delxok="${d.delx}"`);return}
 if(d.delxok){const xn=exName(d.delxok);state.cex[d.delxok][5]=1;state.cex[d.delxok][6]=Date.now();persist();closeOv(true);refresh();undoToast('Deleted '+xn,null);return}
});
document.addEventListener('input',ev=>{const t=ev.target;if(t.id==='plq'){plQ=t.value;document.getElementById('pll').innerHTML=plAddList();return}if(t.classList&&t.classList.contains('wv')){const c=t.value.replace(/[^0-9.,]/g,'');if(c!==t.value)t.value=c;wHint();return}
 if(t.id==='cpq'){cpQ=t.value;document.getElementById('cpl').innerHTML=cpList();return}  if(t.id==='libq'){libQ=t.value;document.getElementById('libl').innerHTML=libList();return}
 if(t.id==='pq'){pick.q=t.value;document.getElementById('pl').innerHTML=pkRows();return}
 if(t.id==='dname'&&draft){draft.t=t.value;return}
 if(t.dataset&&t.dataset.w&&t.dataset.si==null){const k=t.dataset.w,v=num(t.value),lv=lastIn(k),el=t.parentNode.querySelector('.tot');if(el)el.textContent=hint(k,isNaN(v)?(lv!=null?+show(lv):null):v)}});

/* ---------- events ---------- */
document.addEventListener('click',ev=>{if(ev.target===ov){userClose();return}
 const b=ev.target.closest('button');if(!b)return;
 if(b.dataset.close!==undefined){userClose();return}
 if(b.dataset.ex){openEx(b.dataset.ex,b.dataset.n,b.dataset.rx,b.dataset.back);return}
 if(b.dataset.cd){openCd(b.dataset.cd);return}
 if(b.dataset.u){if(state.unit!==b.dataset.u){state.unit=b.dataset.u;persist();syncUnit();refresh()}return}
 if(b.id==='start'){const id=location.hash.slice(3);const pd=state.pend&&state.pend[id];active={sid:id,v:pd?JSON.parse(JSON.stringify(pd.v)):{},ps:pd?Object.assign({},pd.ps):{},cd:null,start:Date.now(),lvl:curLv(id)};if(state.pend)delete state.pend[id];openPre=null;saveActive();skipAnim=true;route();return}
 if(b.id==='cancel'){confirmBox('End this workout?','Nothing from this session will be saved.','End workout','data-cancelok','Keep going');return}
 if(b.dataset.cancelok!==undefined){if(tm)tmClose();active=null;saveActive();closeOv(true);skipAnim=true;route();return}
 if(b.dataset.cdv){active.cd=b.dataset.cdv==='1';saveActive();document.querySelectorAll('[data-cdv]').forEach(x=>x.setAttribute('aria-pressed',x===b));return}
 if(b.id==='finish'){openFin();return}
 if(b.dataset.finv!=null&&active){const fv=b.dataset.finv;if(fv!=='x')active.eff=+fv;else delete active.eff;closeOv(true);const e=finishActive();justSaved=e.ts;if(location.hash==='#menu'||!location.hash)route();else location.hash='menu';return}
 if(b.dataset.del){const e=state.hist.find(x=>String(x.ts)===b.dataset.del);if(!e)return;confirmBox('Delete this workout?',sName(e.s)+', '+dayLc(fmtDay(e.d))+'. This cannot be undone.','Delete workout',`data-delok="${e.ts}"`);return}
 if(b.dataset.delok){const de=state.hist.find(x=>String(x.ts)===b.dataset.delok),dn=de?sName(de.s):'workout';state.gone=(state.gone||[]).concat(+b.dataset.delok);state.hist=state.hist.filter(e=>String(e.ts)!==b.dataset.delok);persist();closeOv(true);if(location.hash.startsWith('#h-')){replaceNav=true;location.hash='history'}else{skipAnim=true;route()}undoToast('Deleted '+dn,null);return}
});
document.addEventListener('input',ev=>{if(ev.target.id==='hnote'){const e=curEntry();if(e){const t=ev.target.value.trim();if(t)e.note=t;else delete e.note;e.ed=Date.now();persist()}return}if(ev.target.id==='notes'&&active){active.note=ev.target.value;saveActive();return}const k=ev.target.dataset&&ev.target.dataset.w,o=wsrc();if(!k||!o)return;const v=num(ev.target.value),si=ev.target.dataset.si;if(si!=null){if(!Array.isArray(o.v[k]))o.v[k]=[];o.v[k][+si]=isNaN(v)?null:toKg(v)}else if(isNaN(v))delete o.v[k];else o.v[k]=toKg(v);if(active)saveActive();else persist()});
document.addEventListener('change',ev=>{const t=ev.target;if(t.dataset&&t.dataset.hd){const e=curEntry();if(e&&/^\d{4}-\d\d-\d\d$/.test(t.value)&&t.value<=ymd()){e.d=t.value;entryTouch(e);refresh()}}});
document.addEventListener('focusin',ev=>{const t=ev.target;if(t.dataset&&t.dataset.w){openK=t.dataset.w;document.querySelectorAll('.wt.open').forEach(x=>{if(!x.contains(t))x.classList.remove('open')});t.closest('.wt').classList.add('open')}});
document.addEventListener('pointerdown',ev=>{if(!ev.target.closest('.wt')){openK=null;document.querySelectorAll('.wt.open').forEach(x=>x.classList.remove('open'))}});
document.addEventListener('click',ev=>{const t=ev.target.closest('[data-tip]');if(!t)return;const g=t.closest('.chart');if(g){g.querySelector('.tip').textContent=t.dataset.tip;g.querySelectorAll('.sel').forEach(x=>x.classList.remove('sel'));t.classList.add('sel')}});
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!ov.hidden)userClose()});
/* a tapped chip in a scrolling row slides fully into view, with a little of the next chip showing (DESIGN.md §4q) */
/* chip rows fade only on the side that has more chips to scroll to (DESIGN.md §4q) */
function chipFade(row){const l=row.scrollLeft>2,r=row.scrollLeft+row.clientWidth<row.scrollWidth-2;row.style.setProperty('--fl',l?'32px':'0px');row.style.setProperty('--fr',r?'32px':'0px')}
document.addEventListener('scroll',ev=>{const t=ev.target;if(t&&t.classList&&t.classList.contains('chips'))chipFade(t)},true);
function chipInView(c){const row=c&&c.closest('.chips');if(!row||row.scrollWidth<=row.clientWidth)return;const r=row.getBoundingClientRect(),b=c.getBoundingClientRect(),pad=40;let dx=0;if(b.right>r.right-pad)dx=b.right-r.right+pad;else if(b.left<r.left+pad)dx=b.left-r.left-pad;if(dx)row.scrollBy({left:dx,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
document.addEventListener('click',ev=>{const c=ev.target.closest&&ev.target.closest('.chips button');if(c)setTimeout(()=>chipInView(c),0)});
/* number fields: tapping selects the whole value so typing replaces it */
document.addEventListener('focusin',ev=>{const e=ev.target;if(e&&e.matches&&e.matches('input.wv,.stepper input')){setTimeout(()=>{try{e.setSelectionRange(0,e.value.length)}catch(x){e.select()}},0)}});
/* steppers: hold + or − to repeat, faster after a moment */
let holdT=null,holdN=0,holdB=null,holdUsed=false;
const holdStop=()=>{clearTimeout(holdT);holdT=null;holdB=null};
document.addEventListener('pointerdown',ev=>{const b=ev.target.closest('.stepper button,[data-wst]');if(!b||b.disabled)return;holdStop();holdB=b;holdN=0;holdUsed=false;
 const tick=()=>{if(!holdB||!holdB.isConnected)return holdStop();holdUsed=true;holdN++;holdB.click();holdT=setTimeout(tick,holdN>12?45:holdN>5?90:150)};holdT=setTimeout(tick,420)});
['pointerup','pointercancel','pointerleave'].forEach(t=>document.addEventListener(t,ev=>{if(holdB&&(t!=='pointerleave'||ev.target===holdB))holdStop()},true));
document.addEventListener('click',ev=>{if(holdUsed&&ev.isTrusted&&ev.target.closest('.stepper button,[data-wst]')){holdUsed=false;ev.stopPropagation();ev.preventDefault()}},true);
/* search fields: some phone keyboards hold text in a suggestion state and skip the input event, so also update on keyup, composition end and change */
const SQ={plq:v=>{plQ=v;const e=document.getElementById('pll');if(e)e.innerHTML=plAddList()},cpq:v=>{cpQ=v;const e=document.getElementById('cpl');if(e)e.innerHTML=cpList()},libq:v=>{libQ=v;const e=document.getElementById('libl');if(e)e.innerHTML=libList()},pq:v=>{if(!pick)return;pick.q=v;const e=document.getElementById('pl');if(e)e.innerHTML=pkRows()}};
const sqLast={};
['keyup','compositionend','change','search'].forEach(t=>document.addEventListener(t,ev=>{const el=ev.target,f=el&&SQ[el.id];if(!f||sqLast[el.id]===el.value)return;sqLast[el.id]=el.value;f(el.value)}));
document.addEventListener('input',ev=>{const el=ev.target;if(el&&SQ[el.id])sqLast[el.id]=el.value},true);
document.addEventListener('input',ev=>{if(['bw','bh','bhf','bhi'].includes(ev.target.id)){bodyClean(ev.target);bodyHints()}if(ev.target.id==='oname')onbA.name=ev.target.value;if(onbLock&&!prefQ&&ev.target.closest&&ev.target.closest('.bodyf'))onbA.body=bodyRead();if(ev.target.id==='oage'){const n=parseInt(ev.target.value,10);if(n>=13&&n<=99)onbA.age=n;else delete onbA.age;{const nb=panel.querySelector('.onbn [data-ob="1"]');if(nb&&onbLock&&!prefQ)nb.textContent=onbI===onbList().length-1?'Start my plan':'Next'}const nt=document.getElementById('oagen');if(nt)nt.hidden=!ageBad(ev.target.value)}});
function syncUnit(){document.querySelectorAll('[data-u]').forEach(x=>x.setAttribute('aria-pressed',x.dataset.u===state.unit))}
let sw=null;const W=88;
const closeAll=ex=>document.querySelectorAll('.swc.open').forEach(c=>{if(c!==ex){c.classList.remove('open');c.style.transform=''}});
document.addEventListener('pointerdown',ev=>{const c=ev.target.closest('.swc');if(!c){if(!ev.target.closest('.delb'))closeAll();return}sw={c,x:ev.clientX,y:ev.clientY,base:c.classList.contains('open')?-W:0,dx:0,go:false}});
document.addEventListener('pointermove',ev=>{if(!sw)return;const dx=ev.clientX-sw.x,dy=ev.clientY-sw.y;if(!sw.go){if(Math.abs(dx)>8&&Math.abs(dx)>Math.abs(dy)){sw.go=true;sw.c.classList.add('drag');closeAll(sw.c)}else if(Math.abs(dy)>10){sw=null;return}else return}
 sw.dx=Math.max(-W-24,Math.min(0,sw.base+dx));sw.c.style.transform=`translateX(${sw.dx}px)`});
const endSw=()=>{if(!sw)return;const c=sw.c;c.classList.remove('drag');if(sw.go){const open=sw.dx<-W/2;c.classList.toggle('open',open);c.style.transform=open?`translateX(${-W}px)`:'';c.dataset.sw=Date.now()}sw=null};
document.addEventListener('pointerup',endSw);document.addEventListener('pointercancel',endSw);
document.addEventListener('click',ev=>{const c=ev.target.closest('.swc');if(c&&(Date.now()-(+c.dataset.sw||0)<350||c.classList.contains('open'))){ev.preventDefault();if(c.classList.contains('open')&&Date.now()-(+c.dataset.sw||0)>350){c.classList.remove('open');c.style.transform=''}}},true);
addEventListener('hashchange',ev=>{if(hSkipU.delete(ev.newURL))return;route()});
applyTheme();setInterval(applyTheme,60000);document.addEventListener('visibilitychange',applyTheme);
let _scrOn=null,_scrRaf=0,_scrT=null;const _top=()=>document.querySelector('.top');
function onScr(){if(_scrRaf)return;_scrRaf=requestAnimationFrame(()=>{_scrRaf=0;const on=scrollY>44;const tt=(document.getElementById('ttl')||{}).textContent;if(on!==_scrOn||tt!==_scrT){_scrOn=on;_scrT=tt;_top().classList.toggle('scr',on);if(on)fitTtl()}})}
function fitTtl(){const t=document.getElementById('ttl'),w=t&&t.parentElement;if(!w)return;const vis=e=>e&&!e.hidden&&getComputedStyle(e).display!=='none'?e.getBoundingClientRect().width:0;const wr=w.getBoundingClientRect(),cs=getComputedStyle(w),pl=parseFloat(cs.paddingLeft),pr=parseFloat(cs.paddingRight),L=vis(document.getElementById('nav')),Rw=vis(document.getElementById('useg'))+vis(document.getElementById('live'))+vis(document.getElementById('more'));const l=pl+L+10,r=pr+Rw+10,sym=Math.max(l,r);if(wr.width-2*sym>=Math.min(t.scrollWidth,240)){t.style.left=sym+'px';t.style.right=sym+'px'}else{t.style.left=l+'px';t.style.right=r+'px'}t.style.maxWidth='none';t.style.transform='translateY(-50%)';t.style.textAlign='center'}
addEventListener('resize',()=>fitTtl());
addEventListener('scroll',onScr,{passive:true});
document.addEventListener('focusin',e=>{if(/^(INPUT|TEXTAREA)$/.test(e.target.tagName))document.body.classList.add('kb')});
document.addEventListener('focusout',()=>setTimeout(()=>{if(!/^(INPUT|TEXTAREA)$/.test((document.activeElement||{}).tagName||''))document.body.classList.remove('kb')},60));
{const nv=performance.getEntriesByType&&performance.getEntriesByType('navigation')[0];if(nv&&(nv.type==='reload'||nv.type==='back_forward')&&location.hash&&location.hash!=='#menu')history.replaceState(history.state,'','#menu')}

