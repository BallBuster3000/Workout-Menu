/* Workout Menu: Stored state: reading, defaults, migration and saving. */
/* ---------- state ---------- */
const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d}catch(e){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v));return true}catch(e){if(typeof lsFull==='function')lsFull(k);return false}}};
/* a save the phone refuses (its storage for the app is full) is never silent: say so once a minute and offer a backup,
   which needs no storage (DESIGN.md 4r) */
let lsWarnAt=0;
function lsFull(k){if(k!=='wm-state'||Date.now()-lsWarnAt<60000||typeof undoToast!=='function')return;lsWarnAt=Date.now();setTimeout(()=>undoToast('This phone has no room left for the app, so recent changes are not saved. Save a backup now.',null,['Back up','data-export']),0)}
let state=Object.assign({unit:guessUnit(),hist:[],last:{},lastm:{},wm:{},rxo:{},cw:{},cex:{},rd:{},seeded:0,gone:[],lastsets:{},rest:15,warm:10,level:'regular',simple:{},onb:0,ans:null,plan:[],sov:{},lvl:{},showLv:null,body:{}},LS.get('wm-state',{}));
if(!state.body||typeof state.body!=='object')state.body={};
/* stored data can be damaged (an old or hand-edited backup, a half-written save, another phone's sync): keep every
   valid record, drop what cannot be read, and put wrong-typed settings back to their defaults, so no page ever
   crashes on it (DESIGN.md 4r). Runs on start, after a sync merge and on restore. */
function tidyState(s){if(!s||typeof s!=='object'||Array.isArray(s))s={};const obj=v=>v&&typeof v==='object'&&!Array.isArray(v),day=v=>typeof v==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(v)&&!isNaN(new Date(v+'T12:00:00'));
 for(const k of['last','lastm','wm','rxo','cw','cex','rd','simple','sov','lvl','body','lastsets','soreDays','tips','dsw','pend','nt'])if(k in s&&!obj(s[k]))s[k]={};
 for(const k of['plan','gone','never','soreLog'])if(k in s&&!Array.isArray(s[k]))s[k]=[];
 const okW=v=>typeof v==='number'&&isFinite(v)&&v>=0&&v<=2000;/* kg; no lift or body is heavier */
 s.hist=(Array.isArray(s.hist)?s.hist:[]).filter(e=>obj(e)&&typeof e.ts==='number'&&isFinite(e.ts)&&day(e.d)&&typeof e.s==='string').map(e=>{if(e.w!=null&&!obj(e.w))e.w={};for(const k in e.w||{})if(!(okW(e.w[k])||(Array.isArray(e.w[k])&&e.w[k].every(okW))))delete e.w[k];if(e.done!=null&&!obj(e.done))e.done={};if(e.dist!=null){if(!obj(e.dist))delete e.dist;else for(const k in e.dist)if(!(typeof e.dist[k]==='number'&&e.dist[k]>0&&e.dist[k]<=1000))delete e.dist[k]}return e});
 for(const d in s.body||{}){const b=s.body[d];if(!day(d)||!obj(b)){delete s.body[d];continue}if(b.w!=null&&!(okW(b.w)&&b.w<700))delete b.w;if(b.h!=null&&!(typeof b.h==='number'&&b.h>50&&b.h<260))delete b.h}
 for(const k in s.cex||{})if(!Array.isArray(s.cex[k]))delete s.cex[k];
 for(const k in s.cw||{})if(!obj(s.cw[k])||(s.cw[k].items!=null&&!Array.isArray(s.cw[k].items)))delete s.cw[k];
 for(const k in s.sov||{})if(!Array.isArray(s.sov[k]))delete s.sov[k];
 if(s.unit!=null&&s.unit!=='kg'&&s.unit!=='lb')s.unit=guessUnit();
 const n=(k,lo,hi,d)=>{if(k in s&&!(typeof s[k]==='number'&&isFinite(s[k])&&s[k]>=lo&&s[k]<=hi))s[k]=d};n('rest',5,600,15);n('warm',0,60,10);n('restW',15,600,90);
 return s}
state=tidyState(state);
/* one value, never a range (DESIGN.md §4q): reps take the low end, time and distance the middle */
const oneRx=r=>typeof r!=='string'?r:r.replace(/(\d+)\s*[-–]\s*(\d+)(\s*)(min|sec|s\b|m\b)?/g,(_,a,b,sp,u)=>{a=+a;b=+b;if(!u)return String(Math.min(a,b))+sp;const m0=(a+b)/2,st=u==='m'?25:m0<10?1:5,mid=Math.round(m0/st)*st;return mid+sp+u});
function oneAll(){const fixIt=it=>{if(Array.isArray(it)){if(typeof it[2]==='string')it[2]=oneRx(it[2])}else if(it&&it.items)it.items.forEach(fixIt)};
 for(const k in META)if(META[k][3])META[k][3]=oneRx(META[k][3]);
 for(const id in S)if(S[id].items)S[id].items.forEach(fixIt);
 for(const k in state.cex||{})if(state.cex[k][3])state.cex[k][3]=oneRx(state.cex[k][3]);
 for(const k in state.rxo||{})state.rxo[k]=oneRx(state.rxo[k]);
 for(const id in state.cw||{})(state.cw[id].items||[]).forEach(x=>{x[1]=oneRx(x[1])});
 for(const id in state.sov||{})(state.sov[id]||[]).forEach(fixIt)}
oneAll();regCW();let curSid=null;
const DATA_V=3;
function guessUnit(){try{const l=(navigator.languages&&navigator.languages[0])||navigator.language||'';const loc=new Intl.Locale(l).maximize();return['US','LR','MM'].includes(loc.region)?'lb':'kg'}catch(e){return/-(US|LR|MM)\b/i.test(navigator.language||'')?'lb':'kg'}}
function wipeData(src){const old=(src.hist||[]).map(e=>e.ts);return{onb:0,ans:null,plan:[],sov:{},lvl:{},showLv:null,level:'regular',simple:{},unit:guessUnit(),rest:15,warm:10,hist:[],last:{},lastm:{},lastsets:{},wm:{},rxo:{},cw:{},cex:{},rd:{},seeded:0,gone:(src.gone||[]).concat(old).slice(-3000),dv:DATA_V}}
if((state.dv||0)<DATA_V){state=Object.assign({},state,wipeData(state));LS.set('wm-state',state);LS.set('wm-active',null);regCW()}
var updGo=()=>{};let active=LS.get('wm-active',null);
if(active&&!S[active.sid])active=null;
const ymd=d=>{d=d||new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const _pdC=new Map();
const pday=s=>{let t=_pdC.get(s);if(t===undefined){t=(()=>{const[a,b,c]=s.split('-').map(Number);return new Date(a,b-1,c)})().getTime();if(_pdC.size>5000)_pdC.clear();_pdC.set(s,t)}return new Date(t)};
const dayDiff=(a,b)=>Math.round((pday(b)-pday(a))/864e5);
const MEMO=new Map(),memo=(k,f)=>{let v=MEMO.get(k);if(v===undefined){if(MEMO.size>20000)MEMO.clear();v=f();MEMO.set(k,v)}return v};
const fmtDay=s=>{const t=ymd();return memo('f'+s+t,()=>{const dd=dayDiff(s,t);if(dd===0)return'Today';if(dd===1)return'Yesterday';return pday(s).toLocaleDateString(undefined,{weekday:'short',day:'numeric',month:'short',...(s.slice(0,4)!==t.slice(0,4)?{year:'numeric'}:{})})})};
const KG=2.20462;
const num=x=>{const v=parseFloat(String(x).replace(',','.').replace(/[^0-9.\-]/g,''));return isNaN(v)||v<0?NaN:v};
const show=kg=>{if(kg==null||!isFinite(kg))return'';const v=state.unit==='kg'?kg:kg*KG;return String(Math.round(v*10)/10)};
const toKg=v=>state.unit==='kg'?v:v/KG;
/* appearance: Device follows the phone, Light and Dark are fixed, By time is light from 7:00 to 19:00 and dark otherwise (DESIGN.md 4t) */
function themeNow(){const t=state.theme||'auto',h=new Date().getHours();return t==='time'?(h>=7&&h<19?'light':'dark'):t==='light'||t==='dark'?t:''}
function applyTheme(){const m=themeNow(),r=document.documentElement;if(m)r.dataset.theme=m;else delete r.dataset.theme;const c=document.querySelector('meta[name=theme-color]');if(c)c.content=(m||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light'))==='dark'?'#000000':'#ffffff'}
const THEMES=[['auto','Device','Follows your phone','<path d="M12 3a9 9 0 1 0 0 18z" fill="currentColor"/><circle cx="12" cy="12" r="9"/>'],['light','Light','Always light','<circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4"/>'],['dark','Dark','Always dark','<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/>'],['time','By time','Light from 7:00 to 19:00, dark after','<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>']];
function themeLbl(){return(THEMES.find(x=>x[0]===(state.theme||'auto'))||THEMES[0])[1]}

var PGC=null,PGM=null,PGB=null;
function applyFs(){const v=[0,1,2].includes(state.fs)?state.fs:0;if(v)document.documentElement.dataset.fs=v;else delete document.documentElement.dataset.fs;if(typeof tmH==='function')tmH()}
applyFs();
function persist(){PGC=null;PGM=null;PGB=null;LS.set('wm-state',state);if(typeof syncSoon==='function')syncSoon()}
function saveActive(){LS.set('wm-active',active);if(!active)setTimeout(updGo,0)}

