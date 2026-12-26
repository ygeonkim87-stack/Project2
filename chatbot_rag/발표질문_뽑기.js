// 발표 파일의 발표자 화면에 있는 "질문과 답"을 꺼내 챗봇 자료로 만든다. 쓰는 법: node 발표질문_뽑기.js 발표파일.html
const fs=require('fs'),vm=require('vm'),h=fs.readFileSync(process.argv[2],'utf8');let c=h.slice(h.lastIndexOf('<script>')+8,h.lastIndexOf('</script>'));
const a=c.indexOf('const S=[');let b=c.indexOf('/* 챗봇');if(b<0)b=c.length;
const any=()=>new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:k===Symbol.iterator?function*(){}:any(),apply:()=>any(),construct:()=>any(),set:()=>true});
const ctx=vm.createContext({document:any(),window:any(),location:{hash:'',search:''},localStorage:any(),addEventListener(){},matchMedia:()=>any(),requestAnimationFrame(){},setTimeout(){},setInterval(){},innerWidth:1920,innerHeight:1080,BroadcastChannel:function(){return any()},ResizeObserver:function(){return any()},IntersectionObserver:function(){return any()},console,history:any(),navigator:any(),getComputedStyle:()=>any()});
c=c.trim().replace(/^\{/,'').slice(0,c.trim().replace(/^\{/,'').indexOf('/* 챗봇'));
const cut=c.indexOf('\n',c.indexOf('const S=['));let S;try{vm.runInContext(c+';globalThis.__S=S',ctx)}catch(e){try{vm.runInContext('globalThis.__S=S',ctx)}catch{}if(!ctx.__S){console.error('읽지 못함',e.message);process.exit(1)}}S=ctx.__S;
const z=x=>String(x).replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim(),out=[];S.forEach((s,i)=>(s.qa||[]).forEach(([q,a])=>out.push({q:z(q),a:z(a),screen:z(s.t),page:i+1})));
fs.writeFileSync(__dirname+'/발표질문.json',JSON.stringify(out,null,1));console.log('발표 질문',out.length,'장',S.length);
