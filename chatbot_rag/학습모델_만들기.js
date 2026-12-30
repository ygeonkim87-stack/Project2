// 학습 1단계: 카드, 예상 질문, 발표 글에서 '이 말은 어느 장 이야기인지' 짝을 모으고, 글자 조각과 뜻 좌표로 바꿔 파이썬에 넘긴다. 채점용 질문은 넣지 않는다.
const fs=require('fs'),P=__dirname+'/',R=JSON.parse(fs.readFileSync(P+'챗봇자료.json','utf8')),E=require('./물어보기_v2.js')(),X=[];
for(const c of R.cards){for(const q of c.q)X.push([q,c.id]);X.push([c.h,c.id],[c.t+' '+c.h+' '+c.d,c.id])}
for(const x of R.qa)X.push([x.q,x.s],[x.a,x.s]);
for(const d of R.docs){X.push([d.t,d.s]);for(const p of d.x.split(/(?<=[요다]\.)\s+/))if(p.length>14)X.push([p,d.s])}
fs.writeFileSync(process.argv[2],JSON.stringify(X.map(([q,y])=>({y,g:E.grams(q),v:[...E.sensevec(q)]}))));console.log('학습할 글',X.length,'고를 답',new Set(X.map(x=>x[1])).size);
