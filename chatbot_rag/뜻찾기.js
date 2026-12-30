// 낱말 조각마다 적어 둔 '뜻 좌표'를 더해 문장의 뜻을 만들고, 뜻이 가까운 문장을 찾는다. 인터넷이나 AI 없이 브라우저에서 바로 계산한다.
function meaning(V,texts){const W=V.words.split(' '),D=V.dim,ix=new Map(W.map((w,i)=>[w,i])),raw=typeof atob==='function'?Uint8Array.from(atob(V.vec),c=>c.charCodeAt(0)):V.vec,A=new Int8Array(raw.buffer),len=new Float32Array(W.length);for(let i=0;i<W.length;i++){let s=0;for(let k=0;k<D;k++)s+=A[i*D+k]**2;len[i]=Math.sqrt(s)||1}
  const cut=t=>{const o=[];for(const w of String(t).normalize('NFC').match(/[가-힣]+|[A-Za-z]+/g)||[]){let a=0,g=[];while(a<w.length){let b=w.length,f=-1;for(;b>a;b--){const x=ix.get((a?'##':'')+w.slice(a,b));if(x!=null){f=x;break}}if(f<0){a++;continue}g.push(f);a=b}o.push(...g)}return o};
  const T=texts.map(cut),df=new Map();for(const t of T)for(const x of new Set(t))df.set(x,(df.get(x)||0)+1);const n=T.length,wt=x=>Math.log(1+(df.has(x)?n/(df.get(x)+1):n/3));
  const vec=t=>{const z=new Float32Array(D);for(const x of t){const w=wt(x)/len[x];for(let k=0;k<D;k++)z[k]+=A[x*D+k]*w}let s=0;for(let k=0;k<D;k++)s+=z[k]*z[k];s=Math.sqrt(s)||1;for(let k=0;k<D;k++)z[k]/=s;return z};
  const M=T.map(vec),go=q=>{const z=vec(cut(q));return M.map(m=>{let s=0;for(let k=0;k<D;k++)s+=m[k]*z[k];return s})};go.has=w=>ix.has(w);go.vec=t=>vec(cut(t));return go}
if(typeof module!=='undefined')module.exports=meaning;
