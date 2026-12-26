// 질문과 가장 가까운 자료를 찾는다. 인터넷이나 AI 없이 글자만 비교한다.
function ragIndex(D){
  const stop=new Set('알려 려줘 줘요 해줘 뭐야 무엇 인가 가요 나요 어때 때요 얼마 마야 어떻 떻게 게돼 있어 어요 이야 니야 거야 는데 은데 에서 으로 하는 한다 합니 니다 대해 해서 설명 궁금 볼까 할까 인지 는지 그게 이게 뭔가 보여 여줘 말해 예요 에요 인가요 건가 요즘 아닌 닌가 한가 이랑 랑은 이거 그런 이런 저런 혹시 진짜 정말 제일 많이 되나 하나 있나 보나 느끼 끼나 끼는 줄은 거예 까요 주세 세요 그럼 그래 래서 수가 나온'.split(' '));
  const syn=[[/(문항|질문|항목).{0,6}(몇 ?개|개수)|몇 ?개.{0,6}(문항|질문)/,'5점 질문 76개 71개 설문 내용'],[/믿는|믿어|믿음/,'신뢰 신뢰함'],[/직원|사원|부하|평사원|일반 ?직/,'실무자'],[/팀장|팀 리더|상급자|간부|매니저/,'관리자'],[/윗사람|보스|리더십/,'상사 경영진'],[/생각|의견|인식/,'답 의견'],[/격차|갭|온도 ?차|다른|다르/,'차이 격차'],[/항목|문항|문제 ?항/,'질문'],[/아이디|식별/,'응답번호'],[/삭제|제거|없앴/,'중복 지웠'],[/모른다|모르겠/,'모름'],[/결측|무응답|비어|빈 ?값/,'결측치 빈칸'],[/퇴사|이직|그만두|관두/,'이직 퇴사'],[/월급|연봉|봉급|보수/,'급여'],[/참여한|참가|몇 ?명|인원|샘플/,'답변 수 표본 응답률'],[/불만|만족/,'만족'],[/불만족|불행|최악|꼴찌|안 ?좋은/,'만족 낮은 부서 최하위'],[/들어 ?주|경청/,'경청 상사'],[/좋아[졌지]|나아[졌지]|나빠|변화|추이|추세/,'추세 변화 평균'],[/몇 ?건|전부|모두 ?몇/,'답변 수 건수'],[/믿는|믿나|믿을/,'신뢰'],[/다른 ?해|해마다|매년/,'3년 기관 재확인'],[/나이|연령|근속|경력/,'나이 근속 조건'],[/때문|원인|이유|탓/,'원인'],[/인정|칭찬|보상/,'성과 인정'],[/회사|기업|민간/,'한국 기업'],[/재택|원격/,'재택근무'],[/일 ?못|저성과|무능/,'저성과자'],[/믿을|신뢰성|정확|맞는 ?숫자/,'검증 신뢰'],[/바뀐|바뀔|개선/,'개선'],[/해야|대책|해결|조치|방안/,'해결 제안 우선순위'],[/업무량|바쁘|야근|과로/,'업무량'],[/요약|결론|한마디/,'결론 요약'],[/출처|어디서/,'데이터 출처']];
  const more=q=>q+' '+syn.filter(x=>x[0].test(q)).map(x=>x[1]).join(' ');
  const tok=s=>{const r=[];for(const w of String(s).toLowerCase().normalize('NFC').match(/[a-z]+[0-9_]*[a-z0-9]*|\d+(?:\.\d+)?|[가-힣]+|%p/g)||[]){if(/[가-힣]/.test(w)){if(w.length===1)continue;for(let i=0;i<w.length-1;i++){const b=w.slice(i,i+2);if(!stop.has(b))r.push(b)}const z=w.replace(/(으로|에서|부터|까지|이랑|별로|이란|은|는|이|가|을|를|의|에|도|로|와|과|랑|란|율)$/,'');for(const x of new Set([w,z]))if(x.length>2)r.push('='+x)}else r.push(w)}return r};
  const W=[['title',3],['questions',2],['keywords',2.5],['text',1],['caution',.5]],df=new Map();
  const docs=D.map(d=>{const m=new Map();let n=0;for(const[k,w]of W)for(const t of tok([].concat(d[k]).join(' '))){m.set(t,(m.get(t)||0)+w);n+=w}for(const t of m.keys())df.set(t,(df.get(t)||0)+1);return{m,n}});
  const avg=docs.reduce((a,d)=>a+d.n,0)/docs.length,N=docs.length,idf=t=>Math.log(1+(N-(df.get(t)||0)+.5)/((df.get(t)||0)+.5));
  // 부서·기관은 이름이나 코드를 말했을 때만 위로 올린다
  const names=D.map(d=>/^[DA]-/.test(d.id)?[d.id.slice(2).toLowerCase(),...[d.title.replace(/ (2024년 결과|3년 결과)$/,''),...d.keywords.slice(d.id[0]==='D'?3:1).filter(x=>/^[가-힣A-Za-z]{2,}$/.test(x)&&x!=='기관')].map(x=>x.toLowerCase().replace(/\(.*?\)|\s/g,''))].concat((d.title.match(/\(([^)]+)\)/)||[,''])[1].toLowerCase()).filter(Boolean):null);
  return (q,k=6)=>{const Q=[...new Set(tok(more(q)))],flat=q.toLowerCase().replace(/\s/g,''),words=new Set(q.toLowerCase().match(/[a-z]+[0-9]*[a-z]*/g)||[]);
    return D.map((d,i)=>{let s=0;for(const t of Q){const f=docs[i].m.get(t);if(f){s+=idf(t)*f*2.2/(f+1.2*(.25+.75*docs[i].n/avg))}}
      let hit=false;if(names[i]){hit=names[i].some(x=>/[가-힣]/.test(x)?x.length>1&&flat.includes(x):words.has(x));s=hit?s*1.6+8:s*.35}else if(d.id.startsWith('T-')){hit=flat.includes(d.title.replace(/\(.*|\s/g,'').toLowerCase());if(hit)s=s*1.3+6}else if(d.id.startsWith('Q-')){hit=words.has(d.id.slice(2).toLowerCase());s=hit?s*1.6+8:s*.75}
      return{d,s,ok:hit||s>=7}}).filter(x=>x.s>0).sort((a,b)=>b.s-a.s).slice(0,k)}
}
if(typeof module!=='undefined')module.exports=ragIndex;
