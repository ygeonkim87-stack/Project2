/* 챗봇: AI가 앞 대화를 보고 질문을 먼저 읽는다. 숫자는 숫자표가 답하고, 설명은 AI가 근거를 읽고 쓴다. AI가 없거나 숫자가 근거와 다르면 준비된 답을 쓴다 */
{const R=JSON.parse($('rag').textContent),E=chatEngine(R,ragAnswer(R.table,R.sa,R.data,ragIndex(R.data)),t=>meaning(R.sense,t)),K=E.kit,log=$('cl'),inp=$('ci'),mk=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
let api=/^https?:$/.test(location.protocol)?null:false,cl=null,asked=false,busy=null,hist=[],lastBox=null;
const here=()=>i<MN?String(i+1):'A'+(i-MN+1),at=s=>s[0]==='A'?MN-1+ +s.slice(1):+s-1;
const note=()=>{$('cn').textContent=api||cl?'숫자는 발표 자료와 공식 문서에 있는 것만 써요. AI가 쓴 글이라 틀릴 수 있으니 근거를 함께 확인하세요.':'발표 자료와 공식 문서에 있는 내용으로만 답해요.'};
const bars=(b,u)=>{const x=mk('div','cb1'),m=u==='%'?100:Math.max(...b.map(v=>Math.abs(v[1])));for(const[n,v,o,t]of b){const g=mk('div');const f=mk('i',o?'o':'');f.style.width=Math.abs(v)/m*100+'%';g.append(f);x.append(mk('span','',n),g,mk('b','',(String(t).replace('-','−'))+(u||'')))}return x};
const tips=(box,a)=>{const x=mk('div','ex');for(const t of a){const b=mk('button','',t);b.type='button';b.onclick=()=>ask(t);x.append(b)}box.append(x)};
const show=(box,r,open)=>{box.textContent='';if(r.typo)box.append(mk('p','cx1',r.typo));if(r.und)box.append(mk('p','cx1',r.und));if(r.recall)box.append(mk('p','ct',`앞에서 물어본 ‘${r.recall}’의 답이에요.`));if(r.guess)box.append(mk('p','ct',`‘${r.guess}’라는 질문으로 이해했어요.`));box.append(mk('p','as',r.h));if(r.d)box.append(mk('p','sb',r.d));if(r.b)box.append(bars(r.b,r.u));if(r.c)box.append(mk('p','ct',r.c));if(r.kind==='none'){if(r.tips)tips(box,r.tips);return}if(r.kind==='off')return;if(r.tips){box.append(mk('p','ct','더 궁금하면'));tips(box,r.tips)}
const ss=[...new Set([...(r.ss||[]),r.s].filter(x=>x&&E.doc.has(x)))].slice(0,3);if(ss.length){const p=mk('div','sl');p.append(mk('span','','근거'));for(const k of ss){const b=mk('button','',E.name(k)+' '+E.doc.get(k).t);b.type='button';b.onclick=()=>{hide();i=at(k);s=S[i].n;if(tab===2)pick(0);else draw();send()};p.append(b)}box.append(p)}
if(r.src)box.append(mk('p','gv','공식 문서: '+r.src));
const t=mk('details');t.open=!!open;t.append(mk('summary','','자세히'));let any=false;if(r.more){t.append(mk('p','',r.more));any=true}const k=ss[0];if(k){t.append(mk('b','',E.name(k)+'에서 한 설명'),mk('p','',E.doc.get(k).x));for(const x of R.qa.filter(x=>x.s===k).slice(0,3))t.append(mk('b','',x.q),mk('p','',x.a));any=true}if(any)box.append(t)};
const H=()=>hist.slice(-5).map(({q,a})=>({q,a}));
const post=async(b,sig)=>{const f=await fetch('/api/chat',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({...b,slide:here(),hist:H()}),signal:sig,redirect:'manual'});if(!f.ok||!/json/.test(f.headers.get('content-type')||'')){if(f.status===404||f.type==='opaqueredirect'||f.ok)api=false;throw 0}api=true;const j=await f.json();if(!j.ok)throw 0;return j};
const viaApi=async(q,ids,num,sig)=>(await post({q,ids},sig)).ans;
const readQ=async(q,sig)=>{if(!cl)return(await post({q,step:'read'},sig)).read;const r=await cl([{role:'user',content:K.READ+'\n\n'+K.readPrompt(q,here(),H())}],{cache:false,signal:sig}),x=K.parseRead(r.text,q,H());if(!x)throw 0;return x};
const viaClaude=async(q,ids,num,sig)=>{const ev=K.evText(ids,num);let bad='';for(let n=0;n<2;n++){const r=await cl([{role:'user',content:K.RULE+'\n\n'+K.prompt(q,ev,here(),hist)+bad}],{cache:false,signal:sig}),a=K.parse(r.text,ev);if(!a.bad)return a;bad='\n\n앞의 답은 근거와 맞지 않는 부분('+a.bad+')이 있어 쓸 수 없었다. 근거에 있는 숫자만 써서 다시 답한다.'}throw 0};
const ask=async t=>{t=t.trim();if(!t||busy)return;if(/^(자세히|상세히?|더 ?자세히)[^가-힣]*( ?(알려|설명|보여|말).*)?$/.test(t)&&lastBox?.querySelector('details')){const d=lastBox.querySelector('details');d.open=true;d.scrollIntoView({block:'nearest'});return}
$('chat').hidden=false;document.body.classList.add('cho');const w=mk('div','qa1'),box=mk('div','an');const me=mk('div','me');me.append(mk('span','','내 질문'),mk('p','',t));w.append(me,box);log.append(w);lastBox=box;const top=()=>{log.scrollTop=w.offsetTop-log.offsetTop};
if(!asked){asked=true;try{cl=await window.claude?.use?.('sample')||null}catch{cl=null}}
let r=null,a=null,full=t;if(api!==false||cl){busy=new AbortController();$('cs').textContent='멈춤';const wait=mk('p','ct','질문을 읽고 있어요');box.append(wait);top();const tm=setTimeout(()=>busy?.abort(),20000);
// 1단계: AI가 질문을 읽는다. 읽지 못하면 규칙으로 읽는다
let g=null;try{g=await readQ(t,busy.signal)}catch{}
const rule=()=>{const s=E.snap(),x=E.route(t,here());if(x.sure&&x.kind!=='none'&&x.kind!=='off')return x;E.back(s);return null};
if(!g)r=E.route(t,here());else if(g.kind==='모호')r=rule()||{kind:'none',h:g.ask||'무엇이 궁금한지 조금만 더 알려 주세요.',d:'이런 뜻이면 눌러 주세요.',tips:g.ex,sure:true};else if(g.kind==='밖')r=rule()||{...E.route(t,here()),sure:true};else{if(g.kind==='확인')r=rule();if(!r){full=g.full;r=E.solve(t,full,here());const z=x=>x.replace(/[^가-힣a-zA-Z0-9]/g,'');if(z(full)!==z(t))r={...r,typo:'',guess:'',und:`‘${full}’ 하고 물은 것으로 이해했어요.`}}}
a=r;const say=r.und;if(!r.sure&&!busy.signal.aborted&&(api!==false||cl)){wait.textContent='자료를 읽고 있어요';try{const ids=[...new Set([...(t.length<14&&hist.length&&g?.kind==='확인'?hist[hist.length-1].ss||[]:[]),...E.evidence(full,r,here())])],num=r.kind==='num'?r.h+' '+r.d:'';const x=await(cl?viaClaude:viaApi)(g?.kind==='확인'&&full!==t?`${t} (${full})`:full,ids,num,busy.signal);x.und=say;a=x.kind==='none'?{...x,tips:r.tips||['결론이 뭐야?','급여와 인정 중에 뭐가 더 중요해?']}:x}catch{a=r}}clearTimeout(tm);busy=null;$('cs').textContent='묻기'}else a=r=E.route(t,here());
note();show(box,a);hist.push({q:full,a:(a.h+' '+a.d).slice(0,300),ss:[a.g,...(a.ss||[a.s])].filter(Boolean).slice(0,2)});top()};
const shut=()=>{$('chat').hidden=true;document.body.classList.remove('cho')};
$('cx').onclick=()=>{shut();inp.focus()};
$('cq').onsubmit=e=>{e.preventDefault();if(busy){busy.abort();return}const t=inp.value;inp.value='';hide();ask(t)};
inp.onkeydown=e=>{if(e.key==='Enter'&&(e.isComposing||e.keyCode===229))e.preventDefault();if(e.key==='Escape'){inp.value?inp.value='':shut();inp.blur()}};
$('chat').addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Escape')shut()});note()}
