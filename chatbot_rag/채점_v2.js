// 새 챗봇 채점. 쓰는 법: node 채점_v2.js 시험/파일.txt [보기]
const fs=require('fs'),e=require('./물어보기_v2.js')();let ok=0,n=0,C={};for(const l of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){if(l[0]==='#')continue;const[q,g]=l.split('|');e.reset();const r=e.route(q,null),t=[r.h,r.d,r.more].join(' ');n++;let k,y;
if(g==='없음'){k='없는 질문';y=r.kind==='none'||r.kind==='off'||/알 수 없|없어요|않았어요|없는 정보/.test(r.h)}else if(g[0]==='='){k='숫자';y=r.kind!=='none'&&g.slice(1).split('&').every(x=>t.includes(x))}else{k='설명';const s=[r.s,r.card&&r.card.id].filter(Boolean);y=r.kind!=='none'&&g.split(' ').some(x=>s.includes(x))}
C[k]=C[k]||[0,0];C[k][1]++;if(y){ok++;C[k][0]++}else if(process.argv[3])console.log('✗',q,'| 정답',g,'| 답',`[${r.kind} ${r.s||''}]`,(r.h+' '+r.d).slice(0,110))}
console.log(`맞음 ${ok}/${n}`,Object.entries(C).map(([k,v])=>`${k} ${v[0]}/${v[1]}`).join(', '));
