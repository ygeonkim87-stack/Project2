// 발표 파일의 발표자 말을 꺼내 대본(.md)으로 만든다. 쓰는 법: node 대본_만들기.js 발표파일.html 저장할파일.md
const fs=require('fs'),vm=require('vm'),h=fs.readFileSync(process.argv[2],'utf8');let c=h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>'));
const any=()=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:k===Symbol.iterator?function*(){}:any(),apply:()=>any(),construct:()=>any(),set:()=>true});
const ctx=vm.createContext({document:any(),window:any(),location:{hash:'',search:''},localStorage:any(),addEventListener(){},matchMedia:()=>any(),requestAnimationFrame(){},setTimeout(){},setInterval(){},innerWidth:1920,innerHeight:1080,BroadcastChannel:function(){return any()},ResizeObserver:function(){return any()},IntersectionObserver:function(){return any()},console,history:any(),navigator:any(),getComputedStyle:()=>any()});
c=c.trim().replace(/^\{/,'');c=c.slice(0,c.indexOf('/* 챗봇'));try{vm.runInContext(c+';globalThis.__S=S',ctx)}catch(e){try{vm.runInContext('globalThis.__S=S',ctx)}catch{}}
const S=ctx.__S,z=x=>String(x).replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim(),G=['표지','Step 0 데이터 준비','Step 1 문제 발견'];
// 소리 내어 읽는 글자 수로 시간을 어림한다 (1분에 300자)
const len=S.map(s=>s.say.reduce((a,t)=>a+z(t).replace(/[“”\s]/g,'').length,0)),tot=len.reduce((a,b)=>a+b,0);let o=`# 발표 대본: 좋은 상사에게 맡겨둔 조직 문제 (Step 0-1)\n\n- **발표 화면**: \`프로젝트2_합본_Step0-1.html\` (${S.length}장)\n- **읽는 시간**: 약 ${Math.round(tot/300)}분 (1분에 300자를 읽는다고 보고 어림한 값)\n- **[클릭]**: 다음 단계로 넘기는 곳\n`,g=-1;
S.forEach((s,i)=>{if(s.g!==g){g=s.g;o+=`\n---\n\n## ${G[g]}\n`}o+=`\n### ${i+1}장. ${z(s.t)}\n\n`+s.say.map((t,k)=>(k?'`[클릭]` ':'')+z(t).replace(/[“”]/g,'')).join('\n\n')+`\n\n> 핵심: ${z(s.one)}\n>\n> 주의: ${z(s.care)}\n`});
o+='\n---\n\n## 예상 질문과 답\n';S.forEach((s,i)=>{if(s.qa.length)o+=`\n### ${i+1}장. ${z(s.t)}\n\n`+s.qa.map(([q,a])=>`- **${z(q)}** ${z(a)}`).join('\n')+'\n'});
fs.writeFileSync(process.argv[3],o);console.log('장',S.length,'글자',tot,'분',(tot/300).toFixed(1));
