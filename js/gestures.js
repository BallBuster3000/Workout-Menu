/* Workout Menu: Drag to reorder and swipe gestures on exercise rows. */
/* drag to reorder: the list stays put while dragging; rows glide aside, the order is written on drop (DESIGN.md §4m) */
let drg=null;
function dragRows(){return[...document.querySelectorAll('.ex [data-ei],.ex [data-eh]')]}
function dragStart(r,x,y,pid){const rows=dragRows(),sy=scrollY,R=rows.map(e=>{const b=e.getBoundingClientRect();return{e,top:b.top+sy,h:b.height}});const me=R.find(o=>o.e===r);
 drg={el:r,id:pid,x0:x,y0:y,y,dx:0,sy0:sy,R,me,oi:R.indexOf(me),t:R.indexOf(me),inG0:r.classList.contains('ind'),inG:r.classList.contains('ind'),moved:false};
 R.forEach(o=>{if(o.e!==r){o.e.style.transition='transform .22s cubic-bezier(.2,.8,.2,1)'}});
 r.style.transition='box-shadow .2s, transform .12s';r.classList.add('drg');document.body.classList.add('dragging');requestAnimationFrame(()=>{if(drg)r.style.transform='scale(1.02)'});
 if(navigator.vibrate||capP('Haptics'))haptic('tick',12);drg.raf=requestAnimationFrame(dragTick)}
function dragMove(y){if(!drg)return;const d=drg,R=d.R,me=d.me,h=me.h,delta=(y+scrollY)-(d.y0+d.sy0);
 d.el.style.transition='box-shadow .2s';d.el.style.transform=`translateY(${delta}px) scale(1.02)`;
 const others=R.filter(o=>o!==me),c=me.top+h/2+delta;let t=0;
 others.forEach((o,k)=>{const vt=o.top-(k>=d.oi?h:0);if(vt+o.h/2<c)t=k+1});
 if(t!==d.t){d.t=t;haptic('tick',4);}
 others.forEach((o,k)=>{const shift=(k>=d.oi?-h:0)+(k>=t?h:0);o.e.style.transform=shift?`translateY(${shift}px)`:''});
 // grouping: between two members of a back-to-back group, or right under its header = inside; at its end, slide right to join, left to leave
 const pv=others[t-1]&&others[t-1].e,nx=others[t]&&others[t].e,pIn=pv&&(pv.dataset.eh!=null||pv.classList.contains('ind')),nIn=nx&&nx.dataset.ei!=null&&nx.classList.contains('ind');
 let inG;if(pv&&pv.dataset.eh!=null)inG=true;else if(pIn&&nIn)inG=true;else if(pIn)inG=d.dx>28?true:d.dx<-28?false:d.inG0;else inG=false;
 if(inG!==d.inG){d.inG=inG;d.el.classList.toggle('ind',inG)}}
function dragTick(){if(!drg)return;const m=80,h=innerHeight-(parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--dock'))||0);let v=0;if(drg.y<m)v=-Math.ceil((m-drg.y)/5);else if(drg.y>h-m)v=Math.ceil((drg.y-(h-m))/5);if(v){scrollBy(0,v);dragMove(drg.y)}drg.raf=requestAnimationFrame(dragTick)}
function dragEnd(){if(!drg)return;cancelAnimationFrame(drg.raf);const d=drg;drg=null;const r=d.el,others=d.R.filter(o=>o!==d.me);
 const changed=d.moved&&(d.t!==d.oi||d.inG!==d.inG0);
 // settle into the slot
 const slotTop=(d.t<others.length?others[d.t].top-(d.t>=d.oi?d.me.h:0):(others.length?others[others.length-1].top+others[others.length-1].h-(others.length-1>=d.oi?d.me.h:0):d.me.top)),delta=slotTop-d.me.top;
 r.style.transition='transform .2s cubic-bezier(.2,.8,.2,1),box-shadow .2s';r.style.transform=changed?`translateY(${delta}px)`:'';r.classList.add('drop');
 setTimeout(()=>{document.body.classList.remove('dragging');d.R.forEach(o=>{o.e.style.transition='';o.e.style.transform=''});r.classList.remove('drg','drop');
  if(!changed){r.classList.toggle('ind',d.inG0);return}
  if(d.t<others.length)others[d.t].e.before(r);else others[others.length-1].e.after(r);r.classList.toggle('ind',d.inG);
  const old=S[editSid||curSid].items,out=[];let cur=null;
  for(const q of dragRows()){if(q.dataset.eh!=null){const g=old[+q.dataset.eh];cur=Object.assign({},g,{items:[]});out.push(cur);continue}
   const[i,j]=q.dataset.ei.split('.').map(Number),x=j<0?old[i]:old[i].items[j];
   if(q.classList.contains('ind')&&cur)cur.items.push(x);else{cur=null;out.push(x)}}
  skipAnim=true;sessEdit(it=>{it.splice(0,it.length,...JSON.parse(JSON.stringify(out)))});refresh()},210)}
document.addEventListener('pointermove',ev=>{if(!drg||ev.pointerId!==drg.id)return;ev.preventDefault();drg.y=ev.clientY;drg.dx=ev.clientX-drg.x0;if(Math.abs(drg.dx)>6||Math.abs(ev.clientY-drg.y0)>6)drg.moved=true;dragMove(ev.clientY)},{passive:false});
document.addEventListener('pointerup',ev=>{if(drg&&ev.pointerId===drg.id)dragEnd()});
document.addEventListener('pointercancel',ev=>{if(drg&&ev.pointerId===drg.id)dragEnd()});
document.addEventListener('touchmove',ev=>{if(drg)ev.preventDefault()},{passive:false});
/* ---------- exercise row gestures: swipe left for Swap/Delete, hold to drag (DESIGN.md §4m) ---------- */
let xg=null,xOpen=null,xSup=false;const XW=164;
const xClose=(r,anim=true)=>{if(!r)return;r.style.transition=anim?'transform .25s cubic-bezier(.32,.72,0,1)':'';r.style.setProperty('--sx','0px');r.classList.remove('xo');if(xOpen===r)xOpen=null;setTimeout(()=>{if(!r.classList.contains('xo')&&!(xg&&xg.r===r))r.classList.remove('xs')},anim?260:0)};
document.addEventListener('pointerdown',ev=>{if(drg)return;const r=ev.target.closest('.gex .edr');if(xOpen&&!xOpen.isConnected)xOpen=null;if(xOpen&&xOpen!==r){xClose(xOpen);if(!ev.target.closest('.xact,#toast,#ov')){xSup=true;setTimeout(()=>xSup=false,600)}}
 if(!r||ev.target.closest('.xact,input,textarea'))return;
 xg={r,id:ev.pointerId,x0:ev.clientX,y0:ev.clientY,sx0:r.classList.contains('xo')?-XW:0,mode:null,hl:r.dataset.ei==null?0:setTimeout(()=>{if(xg&&!xg.mode)r.classList.add('hold')},140),t:r.dataset.ei==null?0:setTimeout(()=>{if(!xg||xg.mode)return;xg.mode='drag';xSup=true;xClose(r,false);r.classList.remove('hold');
  dragStart(r,xg.x0,xg.y||xg.y0,xg.id);xg=null},380)}},true);
document.addEventListener('pointermove',ev=>{if(!xg||ev.pointerId!==xg.id)return;const dx=ev.clientX-xg.x0,dy=ev.clientY-xg.y0;xg.y=ev.clientY;
 if(!xg.mode){if(Math.abs(dy)>8&&Math.abs(dy)>Math.abs(dx)){clearTimeout(xg.t);clearTimeout(xg.hl);xg.r.classList.remove('hold');xg=null;return}if(Math.abs(dx)>8){clearTimeout(xg.t);clearTimeout(xg.hl);xg.r.classList.remove('hold');xg.mode='swipe';xg.r.classList.add('xs');xg.r.style.transition='none';xSup=true}else return}
 if(xg.mode==='swipe'){let v=xg.sx0+dx;if(v>0)v=v/4;if(v<-XW)v=-XW-Math.pow(-XW-v,.7);xg.r.style.setProperty('--sx',v+'px')}},{passive:true});
const xEnd=ev=>{if(xSup)setTimeout(()=>xSup=false,350);if(!xg||ev.pointerId!==xg.id)return;clearTimeout(xg.t);clearTimeout(xg.hl);xg.r.classList.remove('hold');const g=xg;xg=null;if(g.mode!=='swipe')return;
 const v=parseFloat(g.r.style.getPropertyValue('--sx'))||0;g.r.style.transition='transform .25s cubic-bezier(.32,.72,0,1)';
 if(v<-XW-90){const d=g.r.querySelector('.xdl');xClose(g.r,false);d&&d.click();return}
 if(v<-XW/2){g.r.style.setProperty('--sx',-XW+'px');g.r.classList.add('xo');xOpen=g.r}else xClose(g.r)};
document.addEventListener('pointerup',xEnd);document.addEventListener('pointercancel',ev=>{if(xg&&ev.pointerId===xg.id){clearTimeout(xg.t);clearTimeout(xg.hl);xg.r.classList.remove('hold');if(xg.mode==='swipe'){xClose(xg.r)}xg=null}});
document.addEventListener('touchmove',ev=>{if(xg&&xg.mode==='swipe')ev.preventDefault()},{passive:false});
document.addEventListener('click',ev=>{if(xSup){xSup=false;if(!ev.target.closest('.xact,#toast,#ov')){ev.stopPropagation();ev.preventDefault()}}},true);
document.addEventListener('contextmenu',ev=>{if(ev.target.closest('.gex .edr'))ev.preventDefault()});
function undoToast(msg,undo,act){if(typeof tmH==='function')tmH();let t=document.getElementById('toast');if(!t){t=document.createElement('div');t.id='toast';t.setAttribute('role','status');document.body.appendChild(t)}
 t.innerHTML=`<span>${esc(msg)}</span>${undo?'<button type="button">Undo</button>':act?`<button type="button" ${act[1]}>${esc(act[0])}</button>`:''}`;t.className='on';clearTimeout(t._h);if(undo)t.querySelector('button').onclick=()=>{t.className='';undo()};else if(act)t.querySelector('button').addEventListener('click',()=>{t.className=''});t._h=setTimeout(()=>{t.className=''},act?10000:5000)}
function regCW(){for(const id in S)if(S[id].cw)delete S[id];for(const id in state.cw||{}){const c=state.cw[id];const sc=SECS.find(x=>x[0]===c.sec)||SECS[0];S['c-'+id]={t:c.t,path:sc[2],g:sc[3],eq:'custom',w:'',items:c.items.map(([k,rx])=>[k,exName(k),rx,ldOf(k)?1:0]),cw:id,sec:sc[0]}}applyOv()}

