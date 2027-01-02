// 새 챗봇에게 물어본다. 쓰는 법: node 물어보기_v2.js "질문1" "질문2"
const fs=require('fs'),P=__dirname+'/',D=fs.readFileSync(P+'RAG_데이터.jsonl','utf8').trim().split('\n').map(JSON.parse),R=JSON.parse(fs.readFileSync(P+'챗봇자료.json','utf8'));if(fs.existsSync(P+'학습모델.json'))R.learn=JSON.parse(fs.readFileSync(P+'학습모델.json','utf8'));
const legacy=require('./답.js')(R.table,JSON.parse(fs.readFileSync(P+'짧은답.json','utf8')),D,require('./검색.js')(D));
global.chatKit=require('./챗봇AI.js');global.chatMix=require('./섞어계산.js');
module.exports=()=>require('./챗봇엔진.js')(R,legacy,t=>require('./뜻찾기.js')(JSON.parse(fs.readFileSync(P+'뜻낱말.json','utf8')),t));
if(require.main===module){const e=module.exports();for(const q of process.argv.slice(2)){const r=e.route(q,'22');console.log('Q',q,`[${r.kind} ${r.card?r.card.id:r.s||''}]`,r.guess?'~'+r.guess:'','\n  ',r.h,'|',r.d,r.b?'| 막대 '+r.b.map(x=>x[0]+' '+x[3]).join(' / '):'')}}
