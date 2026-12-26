// 문답.json의 질문을 챗봇에게 묻고 정답과 비교한다. 쓰는 법: node 채점.js [문답파일] [옛날]
const fs=require('fs'),P=__dirname+'/',F=process.argv[2]||'문답.json',L=JSON.parse(fs.readFileSync(P+F,'utf8')),old=process.argv[3]==='옛날';
const hit=(e,t)=>e.split('&').every(x=>x.split('~').some(y=>t.includes(y.trim())));
const ask=require('./물어보기.js')(),D=fs.readFileSync(P+'RAG_데이터.jsonl','utf8').trim().split('\n').map(JSON.parse),find=require('./검색.js')(D);
const C={},bad=[];let ok=0,len=0;for(const x of L){let t,a,no;if(old){const h=find(x.q,1)[0];no=!h||!h.ok;t=a=no?'':h.d.title+' '+h.d.text}else{const r=ask(x.q,false);a=r.a;t=r.a+' '+r.sub+' '+r.base;no=r.kind==='못 찾음'||r.kind==='없음'||(x.e==='없음'&&r.id==='L-04')}
 const g=x.e==='없음'?no:(!(no&&!hit(x.e,t))&&hit(x.e,t));len+=a.length;C[x.c]=C[x.c]||[0,0];C[x.c][1]++;if(g){ok++;C[x.c][0]++}else bad.push(`[${x.c}] ${x.q} | 정답 ${x.e} | 답 ${a.slice(0,110)}`)}
console.log(`맞음 ${ok}/${L.length} (${(100*ok/L.length).toFixed(1)}%), 답 평균 ${(len/L.length).toFixed(0)}자`);console.log(Object.entries(C).map(([k,v])=>`${k} ${v[0]}/${v[1]}`).join(', '));if(!old)console.log(bad.join('\n'));
