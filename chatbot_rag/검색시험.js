const fs=require('fs'),D=fs.readFileSync(__dirname+'/RAG_데이터.jsonl','utf8').trim().split('\n').map(JSON.parse),S=require('./검색.js')(D);
const F=process.argv[2]||'시험질문.csv',lo=[],hi=[];let a=0,b=0,n=0,no=0,nn=0;for(const l of fs.readFileSync(__dirname+'/'+F,'utf8').trim().split('\n').slice(1)){const i=l.lastIndexOf(','),q=l.slice(0,i),w=l.slice(i+1).split('|'),r=S(q,8),id=r.map(x=>x.d.id);
 if(w[0]==='없음'){nn++;hi.push([r[0]?+r[0].s.toFixed(1):0]);const ok=!r.length||!r[0].ok;no+=ok;if(!ok)console.log('막지 못함',q,id[0],r[0].s.toFixed(1));continue}
 n++;lo.push([+r[0].s.toFixed(1)]);const p=id.findIndex(x=>w.includes(x));a+=p===0;b+=p>=0;if(p!==0)console.log(p<0?'못 찾음':(p+1)+'번째',q,'→',id.slice(0,4).join(' '));if(!r[0].ok)console.log('  답을 막음',q,r[0].s.toFixed(1))}
console.log(`맨 위에서 찾음 ${a}/${n}, 8개 안에서 찾음 ${b}/${n}, 자료에 없는 질문 구분 ${no}/${nn}`);
let m=0,t=0;for(const d of D)for(const q of d.questions){t++;m+=S(q,3).some(x=>x.d.id===d.id)}console.log(`적어 둔 예상 질문 ${m}/${t} (3개 안)`);
console.log('있는 질문 낮은 점수',JSON.stringify(lo.sort((a,b)=>a[0]-b[0]).slice(0,8)),'없는 질문 점수',JSON.stringify(hi));
