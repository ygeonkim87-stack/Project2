// 질문 제안: 만들면서 시험한 질문 중 챗봇이 제대로 답한 것에서, 지금 쓰는 말과 글자나 뜻이 비슷한 것을 골라 준다. AI를 부르지 않는다
const chatSuggest=(L,E)=>{const nz=s=>s.toLowerCase().replace(/[^가-힣a-z0-9%]/g,''),gr=s=>{const n=nz(s),o=new Set();for(let i=0;i<n.length;i++){o.add(n[i]+'1');if(i+1<n.length)o.add(n.slice(i,i+2))}return o};
  const D=L.map(([q,s])=>({q,s,n:nz(q),g:gr(q)})),df=new Map();for(const d of D)for(const t of d.g)df.set(t,(df.get(t)||0)+1);const w=t=>Math.log(1+D.length/(1+(df.get(t)||0)))*(t.length>1&&t[1]!=='1'?2:.5);
  let V=null;const vec=q=>{try{return E.sensevec(q)}catch{return null}},dot=(a,b)=>{let s=0;if(a&&b)for(let i=0;i<a.length;i++)s+=a[i]*b[i];return s},warm=()=>{if(!V)V=D.map(d=>vec(d.q))};
  const f=(t,slide,k=5)=>{const n=nz(t),out=[],add=d=>{if(out.length<k&&d.n!==n&&!out.some(o=>{let c=0;for(const x of d.g)if(o.g.has(x))c++;return c/Math.min(o.g.size,d.g.size)>.8}))out.push(d)};
    if(n.length<2){for(const d of D)if(d.s===slide)add(d);return out.map(d=>d.q)}
    warm();const g=[...gr(t)],T=g.reduce((a,x)=>a+w(x),0)||1,v=n.length>3?vec(t):null;
    D.map((d,i)=>{let c=0;for(const x of g)if(d.g.has(x))c+=w(x);return{d,z:c/T+(d.n.includes(n)?.6:0)+(d.n.startsWith(n)?.2:0)+.7*Math.max(0,dot(v,V[i]))+(d.s===slide?.12:0)-d.n.length*.002}}).filter(x=>x.z>.55).sort((a,b)=>b.z-a.z).slice(0,40).forEach(x=>add(x.d));return out.map(d=>d.q)};
  f.warm=warm;return f};
if(typeof module!=='undefined')module.exports=chatSuggest;
