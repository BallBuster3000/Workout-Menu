()=>{const Q='button,a[href],input,select,textarea,[role=button]';
const box=e=>{const r=e.getBoundingClientRect();let[t,l,b,rr]=[r.top,r.left,r.bottom,r.right];const a=getComputedStyle(e,'::after');if(a.content&&a.content!=='none'&&a.position==='absolute'){const n=v=>v==='auto'?null:parseFloat(v);const it=n(a.top),il=n(a.left),ib=n(a.bottom),ir=n(a.right);if(it!=null&&it<0)t+=it;if(il!=null&&il<0)l+=il;if(ib!=null&&ib<0)b-=ib;if(ir!=null&&ir<0)rr-=ir}return{t,l,b,r:rr}};
const vis=e=>{if(e.closest('[hidden],[aria-hidden=true]'))return false;const c=getComputedStyle(e);if(c.visibility==='hidden'||c.display==='none'||+c.opacity===0||c.pointerEvents==='none')return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom>0&&r.top<innerHeight};
const els=[...document.querySelectorAll('.top '+Q.split(',').join(',.top ')+',#app '+Q.split(',').join(',#app '))].filter(vis);const B=els.map(e=>[e,box(e)]),out=[];
for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const[a,A]=B[i],[c,C]=B[j];if(a.contains(c)||c.contains(a))continue;
 const ox=Math.min(A.r,C.r)-Math.max(A.l,C.l),oy=Math.min(A.b,C.b)-Math.max(A.t,C.t);if(ox>2&&oy>2){const nm=e=>(e.getAttribute('aria-label')||e.textContent||e.className).trim().slice(0,22);out.push(nm(a)+' × '+nm(c)+' '+Math.round(ox)+'x'+Math.round(oy))}}
return out}
