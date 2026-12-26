// 챗봇에게 여러 질문을 한꺼번에 물어본다. 쓰는 법: node 물어보기.js "질문1" "질문2"
const fs=require('fs'),P=__dirname+'/',D=fs.readFileSync(P+'RAG_데이터.jsonl','utf8').trim().split('\n').map(JSON.parse);
const find=require('./검색.js')(D),QA=JSON.parse(fs.readFileSync(P+'짧은답.json','utf8')),T=JSON.parse(fs.readFileSync(P+'답변표.json','utf8'));
module.exports=()=>require('./답.js')(T,QA,D,find);
if(require.main===module){const a=module.exports();for(const q of process.argv.slice(2)){const r=a(q,false);console.log('Q',q,'\nA',r.a,r.sub?'| '+r.sub:'',`[${r.kind} ${r.id}]`)}}
