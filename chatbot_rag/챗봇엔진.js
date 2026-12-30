// 챗봇의 두뇌. 발표 화면과 사이트가 같은 파일을 쓴다. ① 질문 나누기 ② 숫자는 숫자표 ③ 설명은 답 카드 ④ AI가 쓴 글의 숫자 검사
function chatEngine(R,legacy,sense){
  const card=new Map(R.cards.map(c=>[c.id,c])),doc=new Map(R.docs.map(d=>[d.s,d]));
  // 뜻이 같은 말을 한 낱말로 모은다 (개념 사전)
  const CON=[['저성과동료',/저성과자?|고과[가 ]*나쁜 ?(동료|직원|사람)?|(성과|실적)[가이 ]*(안 ?나|낮|나쁘|부진|떨어)[가-힣]*( ?(동료|팀원|직원|사람))?|일[을 ]*(잘 )?(못|안)[ ]?(하는|해)[ ]?(동료|팀원|직원|사람|애)?|문제 ?(있는|가 있는)? ?(동료|직원|팀원)/g],['그대로',/그대로|방치|놔두|그냥 ?두|내버려|남아 ?있|계속 ?있/g],['내보냄',/나가면|나간|나갔|떠나|떠난|떠났|해고|내보내|내보냈|잘라|자르|내쫓/g],['나아짐',/나아지|나아졌|나아진|좋아지|좋아졌|좋아진|개선|빨라[지졌진]|오른/g],
  ['부서간소통',/(부서|팀|타 ?부서|다른 ?(부서|팀))[ ]?(간|끼리|사이|랑|와|과)?[의 ]*(소통|협업|협력|협조|말이|대화)|협업|협조|(부서|팀)끼리/g],
  ['결재',/업무 ?결재|결재|결제|승인|품의|서류 ?처리|서류|기안|도장|올린[ ]?건|보고서?[를 ]*올|안 ?내려|올린 ?(것|게|거|보고)|허가 ?절차/g],['허가',/허가|허락/g],['자율',/자율성?|재량권?|스스로|알아서|맡겨|맡기|맡긴|위임/g],
  ['발언권',/묻히|발언권|영향력|결정에 ?(영향|반영|참여)|목소리|말발|의견[이을 ]*(반영|안 ?통|통하|묻히|먹히)|반영/g],['경청',/경청|귀담아|들어 ?(주|줘|준)|귀 ?기울|말[은을 ]*(잘 )?(듣|들)/g],
  ['공정',/공정성?|공평|편애|부당|차별|불공평/g],['내인정',/(내가|나는|난|나만|내)[ ]?(받는|받은)? ?(인정|칭찬)|(나는|난|내가) ?(칭찬|인정)/g],['인정',/성과 ?인정|인정|칭찬|알아 ?(주|줘|준|줄)[가-힣]*|몰라 ?(주|줘|준)|티가/g],
  ['급여',/급여|월급|보너스|상여|성과급|연봉|봉급|돈|임금|보수(?!적)/g],['관리자',/관리자|윗분|팀장급?|상급자|간부|매니저|부장|과장|임원|윗사람/g],['실무자',/실무자|팀원|부하 ?직원|평사원|사원|아랫사람|밑에 ?사람|직원/g],['상사',/상사|보스|리더/g],['직급',/직급|직위/g],
  ['비슷비교',/비슷한 ?사람|조건[을 ]*(똑같이|같게|비슷하게)? ?맞|똑같이 ?(맞추|놓고)|통제|보정|빼고 ?(봐도|보면|비교)|같은 ?조건/g],['차이',/차이|격차|갭|온도 ?차|엇갈|딴판|갈리|갈린|갈렸|다르|다른|달라/g],
  ['우연',/우연|운으로|운이|어쩌다/g],['숨은원인',/숨은 ?(원인|변수|이유)|못 ?본 ?(원인|이유)|놓친 ?(다른 ?)?(이유|원인|변수)|(빠진|빠뜨린|누락된) ?(원인|변수|이유)|다른 ?(이유|원인)/g],['해결',/뭐가 ?필요|무엇이 ?필요|어떻게 ?해야|해결책?|대책|처방|고치|고쳐|바꾸|시도|방안|조치|실행/g],['결론',/결론|요약|정리|핵심|한 ?마디|세 ?줄/g],
  ['업무량',/업무량|일이 ?많|바쁘|바빠|과로|야근/g],['새아이디어',/새 ?아이디어|아이디어|새로운 ?(생각|시도|제안|의견)|창의|혁신|참신|제안/g],['젊은',/젊은|청년|mz|20대|30대|신입|어린/g],['빈칸',/빈칸|빈 ?(답|값|칸)|결측치?|무응답|안 ?(쓴|적은|밝힌)|비운|비워|비어 ?둔|비어/g],['중복',/중복|겹치|겹친|겹쳐|두 ?번 ?답/g],['모름',/모름|모른다|모르겠|몰라요|모르는/g],['가중치',/가중치|쏠리|쏠림|치우|대표성|기울/g],
  ['검증',/검증|원본|맞춰 ?봤|틀리|틀린|정확|믿|신뢰할/g],['기준',/기준|임계값?|아래|미만|이하|커트라인/g],['규칙',/규칙|원칙|약속/g],['같음',/똑같|같은 ?결과|마찬가지/g],['같은기관',/(같은|한) ?(기관|부처|회사)/g],['구분점수',/\bauc\b|\broc\b/g],['다시뽑기',/다시 ?뽑|부트스트랩|재표본|표본[이 ]*(바뀌|달라)/g],['찾기',/찾|골라|고르|고를|맞혀|맞힐|미리|탐지|선별/g],['동료',/동료|옆 ?(사람|자리)|주변 ?사람/g],['해마다',/해마다|매년|3년|추세|추이|흐름|오르고|올랐/g],['모델',/모델|인공지능|ai|랜덤포레스트|딥러닝|머신러닝|알고리즘/g],['높음',/(높|좋)(게|은|다|아|을)|최고|1위/g],['낮음',/낮(게|은|다|아)|나쁜|나쁘게|최저|꼴찌/g],['줄음',/줄(었|어|은|인|고|면)[가-힣]*|감소|감축/g],['불만',/불만|불만족|불평|짜증|답답/g],['만족',/만족도?|행복/g],['부서',/부서|팀/g],['기관',/기관|부처/g]];
  const STOP=new Set('어떻게 어때 어떤 무엇 뭐야 뭐가 뭔가 뭐를 뭘 이게 그게 이거 그거 있어 있나 있는 없어 해줘 알려줘 말해줘 설명해줘 보여줘 거야 건가 그런 이런 저런 하는 하면 되면 되는 돼 해 좀 혹시 진짜 정말 그냥 아니야 아닌가 아니 아냐 궁금해 대해 대한 것은 것이 것을 제일 가장 더 많이 얼마나 얼마 나는 우리 사람 그럼 그러면 그래서 근데 이유 왜 때문 때문에 정도 결과 경우 보면 봐도 봤어 했어 하나 수도'.split(' '));
  const JO=/(이라는|라는|이라고|라고|인가요|이에요|예요|에요|입니까|습니까|나요|가요|에서는|에서|으로|부터|까지|에게|한테|이랑|이나|하고|보다|처럼|만|은|는|이|가|을|를|의|에|도|로|와|과|랑|요|야)$/;
  const tok=q=>{let s=' '+String(q).normalize('NFC').toLowerCase()+' ';const r=new Set();for(const[n,re]of CON){let hit=false;s=s.replace(re,()=>{hit=true;return ' '});if(hit)r.add('#'+n)}if(r.has('#내인정')){r.delete('#내인정');r.add('#인정');r.add('나의')};if(r.has('#불만'))r.add('#만족');if(r.has('#모델'))r.delete('#검증');if(/의사결정나무|결정트리/.test(q)){r.delete('#모델');r.add('의사결정나무')}
    for(const w0 of s.match(/[a-z]+[0-9]*|\d+(?:\.\d+)?|[가-힣]+/g)||[]){if(STOP.has(w0))continue;const w=/[가-힣]/.test(w0)&&w0.length>2?w0.replace(JO,''):w0;if(w.length<2&&/[가-힣]/.test(w)||STOP.has(w))continue;r.add(w);if(/[가-힣]/.test(w)&&w.length>2)for(let i=0;i<w.length-1;i++)r.add('~'+w.slice(i,i+2))}return r};
  const U=[];for(const c of R.cards){for(const q of[...c.q,c.t])U.push({q,c,w:1});U.push({q:c.h,c,w:.9})}for(const x of R.qa)U.push({q:x.q,x,w:.94});for(const o of R.old)for(const q of o.q)U.push({q,o,w:.86});
  const df=new Map();for(const u of U){u.k=tok(u.q);for(const t of u.k)df.set(t,(df.get(t)||0)+1)}
  const W=t=>Math.log(1+U.length/((df.get(t)||0)+1))*(t[0]==='~'?.3:t[0]==='#'?1.45:df.get(t)?1:.38),mass=k=>{let s=0;for(const t of k)s+=W(t);return s||1};for(const u of U)u.m=mass(u.k);
  const pageOf=q=>{const b=near(q,9).find(x=>x.u.c&&x.s>=.5);return b?b.u.c:null};
  const TOPIC=new Set('저성과동료 그대로 내보냄 부서간소통 결재 허가 자율 발언권 경청 공정 내인정 인정 급여 비슷비교 우연 숨은원인 해결 결론 업무량 새아이디어 빈칸 중복 모름 가중치 검증 다시뽑기 찾기 모델 나아짐 기준 같은기관 구분점수'.split(' ').map(x=>'#'+x));
  for(const u of U)u.t=[...u.k].filter(t=>TOPIC.has(t));
  const DEF=/뭐야|뭔데|뭐지|뭐예|뭐에|뭔가|뜻|의미|무슨|무엇|설명|정의|왜 ?(썼|쓴|써|사용)|q\d/i;
  const near=(q,n=8)=>{const k=tok(q),m=mass(k),df0=DEF.test(q);if(!k.size&&!SM)return[];const sem=SM?SM(q):null,kt=[...k].filter(t=>TOPIC.has(t)),kc=[...k].filter(t=>t[0]==='#').length;const r=[];for(let ui=0;ui<U.length;ui++){const u=U[ui];let s=0,h=0;for(const t of k)if(u.k.has(t)){s+=W(t);if(t[0]==='#')h++}const lx=s/Math.sqrt(m*u.m),sv=sem?Math.max(0,sem[ui]):lx;let tb=0;if(kt.length&&u.t.length){const c=kt.filter(t=>u.k.has(t)).length;tb=(c>1&&c===kt.length?.08:0)-.04*(u.t.length-c)-.05*(kt.length-c)}
      if(s||sv>.35)r.push({u,lx,sv,s:tb+(lx+sv)/2*u.w*(!df0&&lx<.55&&u.c&&u.c.id[0]==='T'&&+u.c.id.slice(1)<14?.72:1),cov:s/m,h,kc})}r.sort((a,b)=>b.s-a.s);const seen=new Set(),o=[];for(const x of r){const key=x.u.c||x.u.x||x.u.o;if(seen.has(key))continue;seen.add(key);o.push(x);if(o.length>=n)break}return o};
  // 낱말이 같은 정도와 뜻이 가까운 정도를 반반 섞는다
  const SM=sense?sense(U.map(u=>u.q)):null;
  // 장 전체 글로도 찾는다 (AI에게 줄 근거를 넓게 모을 때)
  const BD=R.docs.map(d=>{const c=R.cards.filter(c=>c.s===d.s),k=tok([d.t,d.t,...c.flatMap(c=>[c.h,c.d,...c.q]),d.x].join(' '));return{d,k,m:mass(k)}});
  const pages=(q,n=5)=>{const k=tok(q),m=mass(k);return BD.map(b=>{let s=0;for(const t of k)if(b.k.has(t))s+=W(t);return{s:b.d.s,v:s/m/Math.pow(b.m,.12)}}).filter(x=>x.v>0).sort((a,b)=>b.v-a.v).slice(0,n)};
  // 자료에 없는 것을 묻는지 먼저 본다
  const OUT=[[/예측해|내년|앞으로 ?(몇|얼마)|미래/,'앞으로의 결과를 예측한 자료는 없어요. 2022년부터 2024년까지의 결과만 있어요.'],[/전화번호|주소 ?알려/,'한 사람 한 사람의 정보는 이 자료에 없어요.'],[/날씨|비 ?와|비 ?온|욕해|매출|주식|비트코인|코인|로또|맛집|점심|저녁 ?메뉴|환율|축구|야구|노래|영화/,'이 챗봇은 발표에 나온 분석 결과만 답할 수 있어요.'],[/너는? ?(누구|몇 ?살|이름|뭐야)|네 ?이름|챗봇이야/,'저는 이 발표의 분석 결과를 안내하는 챗봇이에요.'],[/퇴사|이직|그만두|관두|사표/,'이직과 퇴사는 이 발표에서 다루지 않았어요.'],[/(19|20)(1\d|2[015-9]|3\d)년/,'2022년부터 2024년까지의 자료만 있어요.'],[/삼성|현대|엘지|\blg\b|네이버|카카오|애플|sk|구글|테슬라/i,'미국 연방공무원의 자료라 특정 회사의 결과는 없어요.'],[/[가-힣]{2,4} ?(과장|부장|대리|차장|팀장|사원)(님)?[은는이가] ?(뭐라|어떻게|몇)|누가.{0,8}(썼는지|답했는지|썼어)|(부서장|기관장|상사|장관) ?이름|누가 ?(뭐라고|나쁘게)? ?썼/,'한 사람 한 사람의 답이나 이름은 볼 수 없어요. 모은 결과만 있어요.'],[/연봉 ?\d|월급 ?\d|\d+ ?만 ?원/,'급여의 실제 금액은 공개 자료에 없어요. 급여에 만족하는지만 물었어요.'],[/코로나|팬데믹|트럼프|바이든|대통령|선거|정권/,'이런 일의 영향은 이 자료로 알 수 없어요.']];
  const NUMQ=/몇|얼마|비율|퍼센트|프로(?!젝트)|%|점수|순위|(\d+|한|두|세|네|다섯|열) ?(곳|개|군데|번째|위)|누가 ?더|(가장|제일).{0,14}(부서|기관)|(부서|기관|질문).{0,8}(가장|제일)|(만족도?|인정|발언권|결재|소통|공정성|자율성|신뢰|애착|긍정 ?비율|비율)[은는이가]?\??$|20\d\d ?년/;
  const WHY=/왜|이유|까닭|때문|중요|영향|관계|상관|뜻|무슨 ?말|의미|방법|어떻게|하면|으면|이면|면 |아니야|아냐|아닌|잖아|(해도|써도|봐도|안) ?돼|될까|설명|해도|봐도|나쁜 ?거|증명/;
  const ORG=[...new Set([...Object.values(R.table.dept),...Object.values(R.table.ag)].flatMap(d=>[d.n,String(d.n||'').replace(/\(.*?\)/g,'').trim(),String(d.n||'').replace(/^(연방|미국|국립)/,''),...(d.al||[]),...String(d.n||'').split(' ').filter(x=>x.length>3&&/(국|실|부|청|처|사령부|센터|위원회)$/.test(x))]).filter(x=>x&&x.length>1).map(x=>x.toLowerCase()))];
  let last=null;const reset=()=>{last=null;mem=[];legacy.reset&&legacy.reset()};
  const POINT=/^(이|그|여기|지금)? ?(장|페이지|화면|슬라이드|그림|그래프|표|막대|차트)[은는이가을를의에서 ]*|^(이게|이거|여기|이 ?숫자|지금 ?(보는|장))/,SHORT=/^(왜( ?그래| ?그런| ?그렇|요|야)?|이유[는가]?( ?뭐야)?|더|자세히|쉽게|다시|예를? ?들어|무슨 ?(말|뜻)이?야?|그래서|그럼|정말|진짜)[^가-힣]*(데|요|거야|건데|이유가 뭐야)?[?.! ]*$/;
  const out=(kind,o)=>({kind,h:'',d:'',...o});
  // slide=지금 보는 장
  // ---- 대화 이어 가기: 최근 5번의 질문과 답을 기억한다 ----
  const KEEP=5;let mem=[];
  const CNT={y:{2022:[557778,1582112,35],2023:[625568,1609839,39],2024:[674207,1645841,41]},all:1857553},cm=n=>n.toLocaleString('en-US'),man=n=>Math.round(n/1e4)+'만';
  const yearOf=q=>{const m=q.match(/(?:20)?(2[234])년/);return m?2000+ +m[1]:null},manOf=q=>{const m=q.match(/(\d[\d,]*(?:\.\d+)?) ?(만|천)?/g);if(!m)return null;for(const x of m){const v=+x.replace(/[^\d.]/g,'')*(/만/.test(x)?1e4:/천/.test(x)?1e3:1);if(v>=1e5)return v}return null};
  const COUNTQ=q=>/(응답자|응답 ?(인원|수)|답변 ?수|(답|답변|응답|대답|참여|응)(을|에)? ?(한|했|하신|해 ?준)|대답|참여|설문|물어 ?[봤본]|한테 ?보|에게 ?보)/.test(q)&&/몇 ?(명|건|사람|이야|이나|인지)|인원|사람 ?수|(응답자|답변|참여자|대상자?) ?수|총 ?수|명이|건이|얼마나 ?많/.test(q)&&!/여성|남성|여자|남자|관리자|실무자|세 |대는|대가|이상|나이|부서|기관|곳|분석|회귀|줄|빠|모름|빈칸|만족|인정|공정|발언|결재|비율|%|퍼센트|질문|문항|왜|장애|인종|흑인|백인|아시아|군|지수|높게|낮게|긍정|부정|보통|점/.test(q)&&!ORG.some(n=>q.toLowerCase().includes(n))&&!/(?!opm|fevs)\b[a-z]{3,5}\b/i.test(q);
  const TARGET=q=>/대상|받은|받았|보낸|보냈|물어 ?[봤본보]|물었|돌린|돌렸|요청/.test(q);
  // 답한 사람 수와 설문을 받은 사람 수를 늘 함께 말해 헷갈리지 않게 한다
  const count=(q,o={})=>{const y=yearOf(q)||o.y,t=TARGET(q)||o.t,n=manOf(q),c=CNT.y;let pre='';
    if(n){const ty=[2022,2023,2024].find(k=>Math.abs(n-c[k][1])<4e4),ay=[2022,2023,2024].find(k=>Math.abs(n-c[k][0])<1e4),al=Math.abs(n-CNT.all)<1e4;pre=ty&&!t?(/아니|아닐|아닌|틀/.test(q)?`맞아요, ${man(n)}은 답한 수가 아니라 설문을 받은 사람 수예요.`:/라며|라면서|아까|방금|앞에/.test(q)?`${man(n)}은 답한 수가 아니라 설문을 받은 사람 수예요.`:`아니에요. ${man(n)}은 답한 수가 아니라 설문을 받은 사람 수예요.`):t&&ty||ay&&(!y||y===ay)||al?'네, 맞아요.':'그 숫자는 자료와 달라요.'}
    const D='답안지로 세기 때문에 ‘명’ 대신 ‘건’이라고 해요.';let h,d,b;
    if(o.sum){h=`3년을 합치면 답이 ${cm(CNT.all)}건이에요.`;d=`2022년 ${cm(c[2022][0])}건, 2023년 ${cm(c[2023][0])}건, 2024년 ${cm(c[2024][0])}건이에요. 같은 사람이 해마다 답했을 수 있어서 사람 수로 부르지 않아요.`}
    else if(t){h=y?`${y}년에 설문을 받은 사람은 ${cm(c[y][1])}명이에요.`:`설문을 받은 사람은 해마다 약 160만 명이에요.`;d=y?`그중 ${cm(c[y][0])}건, 약 ${c[y][2]}%가 답했어요.`:`2022년 158만, 2023년 161만, 2024년 165만 명이에요. 실제로 답한 것은 56만, 63만, 67만 건으로 그보다 훨씬 적어요.`}
    else if(y){h=`${y}년에 답한 것은 ${cm(c[y][0])}건이에요.`;d=`설문을 받은 ${cm(c[y][1])}명 중 약 ${c[y][2]}%예요. ${D}`}
    else{h=`설문에 답한 것은 2024년 ${cm(c[2024][0])}건, 3년을 합치면 ${cm(CNT.all)}건이에요.`;d=`설문은 해마다 약 160만 명에게 보냈고, 그중 35%, 39%, 41%가 답했어요. ${D}`;b=[2022,2023,2024].map(k=>[k+'년',c[k][0]/1e4,k===2024?1:0,man(c[k][0])])}
    if(pre){d=h+' '+d;h=pre}
    return{...out('num',{h,d,b,u:'',s:(R.cards.find(x=>x.h.includes('1,857,553'))||{}).s||null}),count:{y,t:!!t},sure:true}};
  const DOUBT=/(많|적|높|낮)을 ?[걸껄]|아니었|(넘|많|높)지 ?않아|안 ?넘|(다시|한 ?번 ?더) ?(계산|확인|봐|세어)[가-힣]*|(한|인|된|는) ?거(네|지|구나)|아닐 ?[껄걸]|아닌 ?데|아닌 ?[거것] ?같|아니지 ?않|아니잖|아닌가|틀린 ?[거것]? ?(같|아니|데)?|틀렸|잘못 ?(된|알|말)|이상한데|이상해|확실해|확실한|정말이?야?[?]|진짜[?]|진짜야|(진짜|정말) |정말로|맞아[?]|맞나|맞는 ?거야|라며|라면서|아니야[?.!]*$/,BACK=/아까|방금|처음에?|앞에서|앞에 ?(말|물)|이전에/,SRC=/^(그 ?)?(근거|출처)|어디서 ?(나온|나왔|봤)|어디에 ?(나와|있어)|몇 ?장에/,GO=/^(그럼|그러면|그래서|그중에?서?|그 ?중|거기서?|그건|그게|그거|그 ?(사람|부서|질문|숫자)[가-힣]*|반대로|나머지는|또|그리고)/;
  // 되묻는 말에 새 내용이 들어 있으면(예: 나이 때문 아니야?) 되묻기가 아니라 새 질문으로 본다
  const onlyDoubt=(q,m)=>{if(/왜|때문|아니라는/.test(q))return false;const num=/\d/.test(q),was=num?tok(m.full+' '+m.r.h+' '+m.r.d):new Set(),left=q.replace(/\d[\d,.]*\s*(만|천)?\s*(명|건|%p|%|퍼센트|프로|곳)?(이|가|은|는)?/g,' ').replace(DOUBT,' ').replace(/것|거|같[가-힣]*|답한|답이|숫자|그건|그게|내용|아까|방금|근데|그런데|좀|데|껄|걸|네|요|혹시|진짜|정말|사람|수|인원|응답자?|그렇게|너무|낮아|높아|적어|많아|많이|반대|에이/g,' ');return[...tok(left)].every(t=>/^~/.test(t)||was.has(t))};
  // ---- 오타 고치기: 자료에도 사전에도 없는 말이 아는 말과 글자 획 하나만 다르면 그 말로 읽는다 ----
  const KNOW='남자 여자 남성 여성 관리자 실무자 만족 만족도 발언권 인정 공정성 급여 애착 상사 부서 기관 응답자 응답률 설문 설문자 인원 차이 결재 소통 자율성 신뢰 나이 인종 장애 흑인 백인 아시아 동료 경영진 결론 가중치 전처리 비율 전체 평균 점수 연방교정국'.split(' ');
  const jamo=w=>[...w].flatMap(c=>{const n=c.charCodeAt(0)-0xac00;return n<0||n>11171?[c]:['ㅊ'+Math.floor(n/588),'ㅈ'+Math.floor(n%588/28),'ㅂ'+n%28]}),off1=(a,b)=>{if(a.length!==b.length)return 9;let d=0;for(let i=0;i<a.length;i++)if(a[i]!==b[i])d++;return d};
  const fixTypo=q=>{const f=[],t=q.replace(/[가-힣]{2,}/g,w=>{if(KNOW.some(k=>w.startsWith(k)))return w;for(const cut of[w,w.replace(/(을|를|은|는|이|가|도|의|만|랑|과|와|요)$/,''),w.replace(/(에서|이랑|한테|보다|으로|이요|이야)$/,'')]){if(cut.length<2||/[하되있없]$/.test(cut))continue;if(SM&&SM.has(cut)||df.has(cut))return w;const j=jamo(cut),k=KNOW.find(k=>k.length===cut.length&&off1(j,jamo(k))===1);if(k){f.push([cut,k]);return k+w.slice(cut.length)}}return w});return{q:t,f}};
  // ---- 사람 구성: 남성, 관리자처럼 나눈 사람 수를 3년 모두 답한다 ----
  const DM=R.table.demo,GR=[['DSEX','A',/남자|남성|남직원|남 ?직원/],['DSEX','B',/여자|여성|여직원|여 ?직원/],['DSUPER','B',/관리자|팀장|윗분|간부/],['DSUPER','A',/실무자|일반 ?직원|평사원|부하/],['DAGEGRP','A',/40(세|대)? ?(미만|아래)|젊은|청년/],['DAGEGRP','B',/40(세|대)? ?이상|나이 ?(든|많)/],['DFEDTEN','A',/10년 ?이하|신입/],['DFEDTEN','B',/11 ?~ ?20년/],['DFEDTEN','C',/20년 ?(초과|이상|넘)/],['DRNO','B',/백인/],['DRNO','A',/흑인/],['DRNO','C',/아시아/],['DHISP','A',/히스패닉/],['DDIS','A',/장애/],['DMIL','A',/군 ?(복무|경력|경험|인)|군대 ?(다녀온|갔다 ?온)?|제대(?!로)/]];
  const gOf=q0=>{const q=q0.replace(/남녀/g,'남성 여성'),a=GR.filter(g=>g[2].test(q));return a.length===1?{d:a[0][0],v:a[0][1]}:a.length===2&&a[0][0]===a[1][0]?{d:a[0][0],v:a[0][1],both:true}:null},gn=g=>DM[g.d].v[g.v].replace('경험 있음','경험자').replace('장애 있음','장애가 있는 사람'),YS=[2022,2023,2024];
  const MET=/만족|발언|인정|공정|애착|신뢰|격차|차이|지수|결재|소통|자율|급여|점수|높|낮|긍정|부정|응답률|중요|영향|왜|부서|기관|질문/;
  const gcount=(g,y,und)=>{const D=DM[g.d],c=D.c[g.v],sum=a=>a.reduce((x,z)=>x+z,0),nm=gn(g),k=y?y-2022:-1,wr=s=>s+((s.charCodeAt(s.length-1)-0xac00)%28?'은':'는'),o=Object.keys(D.v).filter(v=>v!==g.v),full=YS.map((_,i)=>R.table.cnt.n[i]-sum(Object.values(D.c).map(a=>a[i])));
    const rest=y?o.map(v=>`${D.v[v]} ${cm(D.c[v][k])}건`).join(', '):o.map(v=>`${D.v[v]} ${cm(sum(D.c[v]))}건`).join(', '),no=y?full[k]:sum(full);
    return{...out('num',{h:y?`${y}년에 답한 ${wr(nm)} ${cm(c[k])}건이에요.`:`3년 동안 답한 ${wr(nm)} 모두 ${cm(sum(c))}건이에요.`,d:(y?`${D.n}${(D.n.charCodeAt(D.n.length-1)-0xac00)%28?'을':'를'} 밝힌 답 중 ${D.s[g.v][k].toFixed(1)}%예요. `:`${D.n}${(D.n.charCodeAt(D.n.length-1)-0xac00)%28?'을':'를'} 밝힌 답 중 2022년 ${D.s[g.v][0].toFixed(1)}%, 2023년 ${D.s[g.v][1].toFixed(1)}%, 2024년 ${D.s[g.v][2].toFixed(1)}%예요. `)+`${rest}이고, ${D.n}${(D.n.charCodeAt(D.n.length-1)-0xac00)%28?'을':'를'} 적지 않은 답이 ${cm(no)}건 더 있어요.`,b:YS.map((z,i)=>[z+'년',c[i]/1e4,y?(i===k?1:0):0,(c[i]/1e4).toFixed(1)+'만']),u:'',s:null}),gc:{g,y:y||null},und,sure:true}};
  // 묶음 이름, 연도, 수를 묻는 말, 조사를 빼고 남는 말이 없을 때만 사람 수를 묻는 것으로 본다 (‘관리자가 더 바빠?’ 같은 질문을 가로채지 않게)
  const onlyG=q=>{let t=q;for(const g of GR)t=t.replace(new RegExp(g[2].source,'g'),' ');t=t.replace(/(20)?2[2-4]년?(도)?|3년( ?치)?|몇 ?(명|건|사람|이나|이야|인지|인데|인가요|이에요|인가)|얼마나|인원|사람 ?수|응답자?|설문자?|답변?(한|했)?|전체|모두|전부|합치면|합쳐서|합계|해마다|동안|각각|각자|씩|둘 ?다|그 ?중|거기|그럼|그러면|그리고|혹시|중에서?|사람들?|직원들?|숫자|알려 ?줘|보여 ?줘|말해 ?줘|궁금해|참여|수(는|가|를|만)?(?![가-힣])|나와|나요|있(어|나|는지)|했(어|나)|(이|인)?(야|에요|예요|지|데|가요)|돼|되|많/g,' ');return !t.replace(/[^가-힣a-zA-Z0-9]+/g,' ').split(' ').some(w=>w&&!/^(을|를|은|는|이|가|도|의|만|에|에서|랑|과|와|요|로|으로|한테|들|들은|들이|들도|좀|다|총|어|수)$/.test(w))};
  // 남녀, 직급처럼 묶음 전체를 한 번에 물으면 각각의 수를 준다
  const pair=(d,y)=>{const D=DM[d],vs=Object.keys(D.v),sum=a=>a.reduce((x,z)=>x+z,0),k=y?y-2022:-1,n=v=>y?D.c[v][k]:sum(D.c[v]),no=y?R.table.cnt.n[k]-vs.reduce((x,v)=>x+n(v),0):sum(R.table.cnt.n)-vs.reduce((x,v)=>x+n(v),0);return{...out('num',{h:`${y?y+'년에':'3년 동안'} 답한 사람은 ${vs.map(v=>`${D.v[v]} ${cm(n(v))}건`).join(', ')}이에요.`,d:`${D.n} 칸을 비운 답이 ${cm(no)}건 더 있어요.`,b:vs.map((v,i)=>[D.v[v],n(v)/1e4,i?0:1,(n(v)/1e4).toFixed(1)+'만']),u:'',s:null}),gc:{g:{d,v:vs[0]},y:y||null},sure:true}};
  const gFollow=q0=>{const q=q0.replace(/남[녀여](?=$|[^가-힣]|는|가|를|별| )/g,'남자 여자'),w=q.replace(/[^가-힣a-zA-Z0-9]/g,'').length,g=gOf(q),y=yearOf(q),lm=mem[mem.length-1],cnt=/몇 ?(명|건|사람|이야|이나)|인원|사람 ?수|명이|(남자|여자|남성|여성|자) ?수|얼마나 ?(돼|되|있|많)/.test(q),all=/전체|3년|합치|합쳐|모두|전부|해마다/.test(q);
    const bare=/^(그럼 ?|그러면 ?|그게 ?|그건 ?)?(몇 ?(명|건|사람)|인원)[가-힣]{0,4}[?.! ]*$/.test(q),lg=lm&&!lm.r.count&&!lm.r.gc&&lm.r.kind==='num'&&/답한 사람 중/.test(lm.r.h)?gOf(lm.full):null;if(bare&&lg)return gcount(lg,yearOf(lm.full)||null,`앞에서 물어본 ${gn(lg)}의 수로 이해했어요.`);
    // 최근 5번 안에서 사람 수를 말하던 중이면 그 연도 범위를 그대로 이어받는다
    const cv=[...mem].reverse().find(x=>x.r.count||x.r.gc),near=lm&&(lm.r.count||lm.r.gc),yr=y||(all?null:cv?(cv.r.count||cv.r.gc).y:null);
    if(g&&onlyG(q)&&!/(자|성|원)만 ?(답|응답|설문|참여)|다 ?(여|남)/.test(q)&&w<=26&&!/비율|%|퍼센트|프로/.test(q)){if((cnt||near)&&g.both)return pair(g.d,yr);if(cnt||near)return gcount(g,yr,near?`앞에서 말한 ‘${yr?yr+'년':'3년 전체'} 응답자’ 중 ${gn(g)}의 수로 이해했어요.`:null);
      if(!lm||w<=4&&lm.r.kind!=='num'){const r=gcount(g,yr,`‘${gn(g)}’만 적으셔서, 답한 사람 수부터 보여 드려요.`);r.tips=[`${gn(g)} 만족은 몇 %야?`,`${gn(g)} 발언권은?`];return r}}
    if(near&&lm.r.gc&&!g&&!MET.test(q)&&w<=14){if(y)return gcount(lm.r.gc.g,y);if(all)return gcount(lm.r.gc.g,null,`앞에서 말한 ${gn(lm.r.gc.g)}의 3년 전체 수로 이해했어요.`);if(/비율|퍼센트|프로|%/.test(q)&&!/\d/.test(q)){const g=lm.r.gc.g,y=lm.r.gc.y,r=gcount(g,y),D=DM[g.d];return{...r,h:y?`${y}년에 답한 사람 중 ${gn(g)}의 비율은 ${D.s[g.v][y-2022].toFixed(1)}%예요.`:`답한 사람 중 ${gn(g)}의 비율은 2022년 ${D.s[g.v][0].toFixed(1)}%, 2023년 ${D.s[g.v][1].toFixed(1)}%, 2024년 ${D.s[g.v][2].toFixed(1)}%예요.`,d:`${D.n} 칸을 적은 답만 놓고 계산했어요.`,b:D.s[g.v].map((x,i)=>[2022+i+'년',x,y?(i===y-2022?1:0):(i===2?1:0),x.toFixed(1)+'%'])}}if(/나머지|반대/.test(q)){const v=Object.keys(DM[lm.r.gc.g.d].v).find(v=>v!==lm.r.gc.g.v);return gcount({d:lm.r.gc.g.d,v},lm.r.gc.y)}}
    return null};
  const say=r=>[r.h,r.d,r.more].filter(Boolean).join(' '),exact=r=>r.more&&/\d/.test(r.more)&&r.kind==='old'?r.more:'';
  const again=(m,h,d)=>({...m.r,h,d,guess:null,recall:null,sure:true,again:true,orig:m.r.orig||m.r});
  const FULL=[...Object.values(R.table.dept),...Object.values(R.table.ag)].map(d=>[String(d.n||''),...(d.al||[])]);
  const METRIC=/만족도?|발언권|성과 ?인정|인정|공정성|애착|신뢰|응답률|격차|차이|지수/;
  const follow=(q,slide)=>{const m=mem[mem.length-1];if(!m)return null;const w=q.replace(/[^가-힣a-zA-Z0-9]/g,'').length,n=manOf(q)||(q.match(/\d+(?:\.\d+)?/)||[])[0];
    // 앞에서 나눈 말을 다시 찾는다
    if(BACK.test(q)&&w<=26&&!(/몇 ?(명|건)|인원/.test(q)&&mem.some(x=>x.r.count))){let t=/처음/.test(q)?mem[0]:null;if(!t&&n)t=[...mem].reverse().find(x=>say(x.r).replace(/,/g,'').includes(String(q.match(/\d[\d,.]*/)[0]).replace(/,/g,'')));if(!t){const k=[...tok(q)].filter(x=>!/^~/.test(x)&&!/아까|방금|처음|앞|이전|말|물|얘기|이야기|내용|다시|답/.test(x));const f=g=>[...mem].reverse().find(x=>{const a=tok(g(x));return k.some(y=>a.has(y))});t=k.length?f(x=>x.q)||f(x=>x.r.h):m}if(t){if(t.r.count&&n)return count(q,t.r.count);return{...again(t,t.r.h,t.r.d),recall:t.q}}return out('none',{h:'최근 다섯 번의 대화에서는 그 내용을 찾지 못했어요.',d:'질문을 다시 적어 주시면 찾아볼게요.',tips:[],sure:true})}
    if(SRC.test(q)&&w<=14&&!/공식/.test(q))return again(m,m.r.src?`OPM 공식 문서 ‘${m.r.src}’에 있는 내용이에요.`:m.r.s&&doc.has(m.r.s)?`${kit.name(m.r.s)} ‘${doc.get(m.r.s).t}’에 있는 내용이에요.`:'공개된 설문 원본을 계산한 값이에요.',exact(m.r)||(m.r.orig||m.r).h);
    if(m.r.count&&/%|퍼센트|프로/.test(q)&&n&&w<=18){const y=[2022,2023,2024].find(k=>CNT.y[k][2]===+n);const r=count('',{y:y||m.r.count.y});return{...r,h:y?`네, ${y}년에 답한 비율이 ${n}%예요.`:'그 비율은 자료와 달라요.',d:'설문을 받은 사람 중 2022년 35%, 2023년 39%, 2024년 41%가 답했어요.',b:null}}
    // 최근 5번 안에 응답자 수를 이야기했다면 그 이야기로 이어서 답한다
    const cv=[...mem].reverse().find(x=>x.r.count),plain=!/만족|발언|인정|공정|애착|신뢰|격차|결재|소통|부서|기관|여성|남성|관리자|실무자/.test(q)&&!orgIn(q);
    if(cv&&plain&&w<=24){if(BACK.test(q)&&/몇 ?(명|건)|인원/.test(q))return{...count('',{y:cv.r.count.y,t:cv.r.count.t}),recall:cv.q};if(manOf(q))return count(q,cv.r.count);if(/몇 ?(명|건)/.test(q)&&yearOf(q)&&w<=14)return count(q,{t:false});if(TARGET(q)&&/답한/.test(q))return{...count(''),h:'설문을 받은 사람과 답한 사람은 달라요.',d:'설문은 2024년에 1,645,841명에게 보냈고, 답한 것은 674,207건이에요. 앞에서 말한 수는 '+(cv.r.count.t?'받은 사람':'답한')+' 수예요.'}}
    // 맞는지 되묻는 말: 숫자를 다시 확인해 준다
    if(DOUBT.test(q)&&w<=24&&onlyDoubt(q,m)){
      if(m.r.count||n&&manOf(q)&&/답|응답|설문|명|건|\d ?만/.test(q)){const o=m.r.count||{};if(!n&&m.r.count){const r=count('',o);return{...r,h:'네, 다시 확인해도 같아요.',d:r.h+' '+r.d}}return count(q,o)}
      if(m.r.kind==='none')return null;const z=m.r.orig||m.r,vals=r=>((r.h+' '+r.d).replace(/(\d),(?=\d{3})/g,'$1').match(/\d+(?:\.\d+)?/g)||[]),hit=r=>vals(r).find(v=>+v===+n)||vals(r).find(v=>v.includes('.')&&Math.round(+v)===+n),has=n&&hit(z);if(n&&!has){const t=[...mem].reverse().find(x=>hit(x.r.orig||x.r));if(t){const u=t.r.orig||t.r;return{...again(t,u.h,u.d),recall:t.q}}}
      return again(m,has?has===String(n)?`네, ${n}${(say(z).match(new RegExp(String(n).replace('.','\\.')+'(%p|%|명|건|곳)'))||[])[1]||''} 맞아요.`:`네, 정확히는 ${has}%이고 반올림하면 ${n}%예요.`:n?`자료에는 ${n}${/%|퍼센트|프로/.test(q)?'%라':/[2459]$/.test(n)?'라':'이라'}는 값이 없어요.`:m.r.src?'네, 공식 문서를 다시 봐도 같아요.':'네, 발표 자료를 다시 봐도 같은 결과예요.',(exact(z)||z.h+' '+z.d)+(!(z.card&&z.b&&z.b.length>1&&/%/.test(z.u||'')&&!z.c)?'':' 다만 함께 움직인다는 뜻이지, 원인이라는 뜻은 아니에요.'))}
    if(/^왜[ ]?(그래|그런|그렇|달라|다른|차이|낮|높|줄|늘|올|적|많)?[가-힣 ]{0,5}[?.! ]*$/.test(q)&&w<=8&&m.r.kind!=='none'){if(m.r.count)return{...again(m,'왜 답하지 않았는지는 이 자료로 알 수 없어요.','답하지 않은 사람의 이유는 묻지 않았어요. 대신 답한 사람이 한쪽으로 쏠리지 않게 가중치를 적용했어요.'),b:null};return{...again(m,'왜 그런지는 이 자료로 알 수 없어요.',`확인한 것은 여기까지예요. ${(m.r.orig||m.r).h}`)}}
    if(/작년|올해|재작년|요즘|년 ?전/.test(q)&&w<=8)return out('none',{h:'가장 최근 자료는 2024년이에요.',d:'2022년, 2023년, 2024년 중에서 연도를 넣어 물어봐 주세요.',tips:[],sure:true});
    if(m.r.count&&/(낮|적|부족)(지|은 ?거|은 ?편|은데|네|어[?]?$)/.test(q)&&w<=14)return{...again(m,'네, 절반이 넘는 사람은 답하지 않았어요.','그래서 답한 사람이 한쪽으로 쏠리지 않게 가중치를 적용했어요. 그래도 답하지 않은 사람의 생각까지는 알 수 없어요.'),b:null};
    if(m.r.count&&w<=16&&!/만족|발언|인정|공정|애착|신뢰|격차|결재|소통|부서|기관/.test(q)&&!orgIn(q)){const y=yearOf(q);if(/합치|합하|전부|모두|총|(?<!\d)3년/.test(q))return count(q,{...m.r.count,sum:!m.r.count.t});if(TARGET(q))return count(q,{y:m.r.count.y,t:true});if(y&&w<=12)return count(q,m.r.count);if(/답|응답|대답/.test(q)&&!/률|비율|왜/.test(q))return count(q,{y:m.r.count.y});if(/응답률|비율|몇 ?(%|퍼센트|프로)/.test(q)){const r=count(m.q,m.r.count);return{...r,h:'답한 비율은 2022년 35%, 2023년 39%, 2024년 41%예요.',d:'3년 동안 조금씩 올랐어요. 그래도 절반이 넘는 사람은 답하지 않았어요.',b:null}}}
    return null};
  // 짧게 이어 묻는 말은 앞 질문에서 빠진 것(부서, 연도, 무엇을 물었는지)을 채운다. 최근 5번까지 거슬러 찾는다
  const fill=q=>{const w=q.replace(/[^가-힣a-zA-Z0-9]/g,'').length;if(!mem.length||w>18)return null;const org=t=>{const c=FULL.map(a=>a.find(x=>x.length>2&&t.includes(x))||(a[0].split(' ').slice(-1)[0].length>2&&t.includes(a[0].split(' ').slice(-1)[0])?a[0].split(' ').slice(-1)[0]:'')?a[0]:'').filter(Boolean);return c[0]||null},o=org(q),me=(q.match(METRIC)||[])[0],find=f=>{for(let k=mem.length-1;k>=0;k--){const v=f(mem[k]);if(v)return v}return null},lm=mem[mem.length-1];
    if(o&&!me&&w<=o.replace(/\s/g,'').length+5){const v=find(x=>(x.full.match(METRIC)||[])[0]);if(v)return`${o} ${v}은?`}
    const th=/거기|그 ?(부서|기관|곳)|그곳/.test(q),wo=th?find(x=>x.said):lm.org;if(me&&!o&&wo&&w<=me.replace(/\s/g,'').length+(th?9:5))return`${wo} ${me}은?`;
    if(me&&!o&&!gOf(q)&&lm.r.gc&&w<=me.length+5)return`${gn(lm.r.gc.g)} ${me}은?`;
    if(lm.r.kind!=='num'&&yearOf(q)&&w<=9&&!me){const v=(lm.full.match(METRIC)||lm.r.h.match(METRIC)||[])[0];if(v)return`${yearOf(q)}년 ${v}은?`}
    if(/보다/.test(q)&&w<=12&&[...tok(lm.full)].some(t=>TOPIC.has(t)))return{join:q.replace(/보다.*/,'')+' '+lm.full+' 뭐가 더 중요해',last:lm.full};
    if(GO.test(q)&&w<=18&&![...tok(q)].some(t=>TOPIC.has(t)&&t!=='#해결'))return{join:lm.full+' '+q.replace(GO,'').trim(),not:lm.r.card,last:lm.full};
    return null};
  const orgIn=q=>{const a=FULL.find(a=>a.some(x=>x.length>2&&q.includes(x)));return a?a[0]:null};
  // 두 묶음의 3년 흐름을 한 번에 묻는 말: 해마다의 값을 모두 준다
  const both3=q=>{const g=/3년|해마다|추이|흐름/.test(q)&&!yearOf(q)?gOf(q):null;if(!g||!g.both||/왜|이유/.test(q))return null;const D=DM[g.d],vs=Object.keys(D.v);if(vs.length!==2)return null;const ratio=/비율|몇 ?(%|퍼센트)/.test(q)&&!/만족|발언|인정|공정|애착|신뢰/.test(q),k=ratio?null:(ALI.find(a=>a[0].test(q)&&!/결재|소통|자율/.test(q))||[])[1],I=k&&R.table.item[k]&&R.table.item[k].g,val=v=>ratio?D.s[v]:I&&I[g.d+v];if(/차이|격차/.test(q)||!vs.every(v=>val(v)&&val(v).every(x=>x!=null)))return null;const nm=ratio?'답한 사람 중 비율':/^Q72$/.test(k)?'조직 만족':(q.match(METRIC)||['긍정 비율'])[0],p=v=>`${D.v[v]} ${YS.map((y,i)=>`${y}년 ${val(v)[i].toFixed(1)}%`).join(', ')}`;
    return{...out('num',{h:`2024년 ${nm}은 ${vs.map(v=>`${D.v[v]} ${val(v)[2].toFixed(1)}%`).join(', ')}예요.`.replace(/(도|이)은 /,'$1는 '),d:vs.map(p).join('. ')+'예요.',b:vs.flatMap((v,j)=>YS.map((y,i)=>[`${D.v[v]} ${y}`,val(v)[i],j?0:1,val(v)[i].toFixed(1)])),u:'%',s:null}),again:true,sure:true}};
  // ---- 공식 문서: OPM의 기술보고서, 코드북, 지수 설명서를 쉽게 옮긴 카드. 발표 자료에 더 가까운 답이 있으면 그쪽을 먼저 쓴다 ----
  const OF=R.off||{cards:[],items:{},rate:[]},OU=OF.cards.flatMap(c=>[...c.q,c.t].map(q=>({q,c,k:tok(q)}))),odf=new Map(df);for(const u of OU)for(const t of u.k)odf.set(t,(odf.get(t)||0)+1);
  const OW=t=>Math.log(1+(U.length+OU.length)/((odf.get(t)||0)+1))*(t[0]==='~'?.3:t[0]==='#'?1.45:odf.get(t)?1:.38),om=k=>{let s=0;for(const t of k)s+=OW(t);return s||1};for(const u of OU)u.m=om(u.k);const OS=sense&&OU.length?sense(OU.map(u=>u.q)):null;
  const GOVW=/공식|기술 ?보고서|보고서|코드북|매뉴얼|설명서|문서/i;
  // 공식 문서에만 있는 이야기: 이 말이 나오면 그 카드를 앞에 둔다
  const HINT=[[/법(으로|에|이|적)|의무/,'G2'],[/계약직|정무직|나사|nasa|보훈부|증권거래|설문 ?대상은|참여 ?(안|하지)/i,'G3'],[/전수 ?조사(야|인가|였)|표본(?!.*다시)|오차/,'G4'],[/2022.*(몇 ?월|언제|기간|달라진)/,'G6'],[/(설문|조사).*(몇 ?월|기간|며칠)|(몇 ?월|언제).*(설문|조사)(?!.*(시작|부터))/,'G5'],[/(질문|문항).{0,4}(총|모두|전체)|(총|모두|전체).{0,6}(질문|문항)|설문지/,'G7'],[/중간에|하다 ?만|완료 ?기준|거절/,'G9'],[/응답률.*(계산|공식|구하|식)|aapor/i,'G10'],[/응답률.*(20(20|21)|5년)|20(20|21).*응답률|(크기|규모|큰|작은|소형|대형|중형).*응답률/,'G11'],[/^(?!.*(큰|작은|소형|대형|중형|크기|규모)).*((기관|부처).*응답률|응답률.*(기관|부처))/,'G12'],[/상사 ?(점수|지수).*(질문|문항|구성|만들|만든)/,'G25'],[/리더십 ?(점수|지수).*(질문|문항|구성|만들|만든)/,'G26'],[/opm.*(신경|개선|과제|살펴)|공식.*(결론|과제)/i,'G34'],[/가중치.*(이유|왜)|왜.*가중치/,'G13'],[/^(?!.*(이유|왜)).*가중치.*(순서|단계|만드|만들|계산|과정)|레이킹/,'G14'],[/postwt/i,'G15'],[/(긍정|중립|부정).*(정의|계산|기준)/,'G16'],[/(팀 ?리더|팀장|임원).*(관리자|실무자)/,'G47'],[/마스킹|비식별|개인정보|누가 ?답했는지|알아낼/,'G19'],[/(20대|30대|50대)(?!.*(만족|비율|프로|%|퍼센트|몇|얼마))/,'G20'],[/gsi/i,'G23'],[/eei|몰입 ?(여건|지수|도)/i,'G24'],[/exi/i,'G27'],[/pci|성과 ?자신감/i,'G28'],[/공식.*(높)/,'G32'],[/공식.*(낮)/,'G33'],[/대표(한|성|할)/,'G36'],[/(세대|mz)(?!.*만족)/i,'G37'],[/(크기|규모|큰 ?기관|작은 ?기관).*(만족|점수|몰입)|(만족|점수).*(크기|규모|큰 ?기관|작은 ?기관)/,'G38'],[/거꾸로|역문항|부정 ?문항/,'G39'],[/dei|다양성|지워|삭제/i,'G42'],[/결재.*공식|공식.*결재/,'G45'],[/(인사관리처|opm).*결재|결재.*(인사관리처|opm)/i,'G44']];
  const gnear=(q,n=3)=>{const k=tok(q),m=om(k),sv=OS?OS(q):null,o=new Map();OU.forEach((u,i)=>{let s=0;for(const t of k)if(u.k.has(t))s+=OW(t);const v=(s/Math.sqrt(m*u.m)+(sv?Math.max(0,sv[i]):0))/(sv?2:1);if(v>(o.get(u.c)||0))o.set(u.c,v)});const hs=HINT.filter(h=>h[0].test(q)).map(h=>h[1]);for(const c of OF.cards){const i=hs.indexOf(c.id);if(i>=0)o.set(c,Math.min(1,(o.get(c)||0)+.4))}if(hs.includes('G13'))for(const c of OF.cards)if(c.id==='G14')o.delete(c);return[...o].map(([c,s])=>({c,s})).sort((a,b)=>b.s-a.s).slice(0,n)};
  const gov=(c,s)=>out('gov',{h:c.h,d:c.d,more:c.x,src:c.src,g:c.id,score:s,sure:s>=.7});
  // 질문 원문: 번호나 주제로 찾아 영어 문장, 해마다의 번호, 보기를 알려 준다
  const ALI=[[/발언권|목소리/,'Q25'],[/내가 ?받는 ?인정/,'Q69'],[/인정/,'Q17'],[/결재|승인/,'Q41'],[/공정|편애/,'Q45'],[/급여|월급/,'Q71'],[/직무 ?만족|일 ?만족/,'Q70'],[/추천/,'Q46'],[/만족/,'Q72'],[/경청|말을 ?(잘 ?)?(듣|들)/,'Q50'],[/존중/,'Q51'],[/상사.{0,4}(신뢰|믿)|신뢰/,'Q52'],[/소통/,'Q60'],[/애착/,'Q88'],[/자율/,'Q13'],[/업무량/,'Q5'],[/공익/,'Q90']];
  const wording=q=>{if(!/원문|영어|영문|원래 ?(질문|문장|문항|문구)|(질문|문항)[의은는이가 ]*(문구|문장|번호|보기|선택지)|선택지|몇 ?번 ?(질문|문항|이야|이었)/.test(q)||/왜|다른|달라|바뀌|부정|거꾸로|방향/.test(q))return null;const y=yearOf(q),n=(q.match(/q ?(\d{1,2})/i)||q.match(/(\d{1,2})번/)||[])[1];let k=null;
    if(n){k=y===2022?Object.keys(OF.items).find(k=>OF.items[k][1]==='Q'+ +n):'Q'+ +n;if(!OF.items[k])return null}else k=(ALI.find(a=>a[0].test(q))||[])[1];const v=OF.items[k];if(!v)return null;const nm=k==='Q41'?'업무 결재가 내 일을 제때 끝낼 수 있게 됨':(R.table.item[k]||{}).t;
    const nn=v[1]?`이 질문은 2022년 ${v[1]}, 2023년 ${v[2]}, 2024년 ${k}예요.`:`이 질문은 2023년 ${v[2]}, 2024년 ${k}예요. 2022년에는 없었어요.`,en=`영어 원문은 “${v[0]}”이에요.`,nf=/몇 ?번|번호/.test(q);
    return{...out('gov',{h:nf?nn:en,d:`뜻은 ‘${nm}’이에요. ${nf?en:nn}`,more:`보기: ${v[3]}`+(v[1]&&v[2]?'\n세 해 모두 같은 내용을 물었어요.':v[2]?'\n2023년에 새로 생긴 질문이에요.':''),src:'2022·2023·2024 코드북'}),sure:true}};
  const rateOf=q=>{if(!/응답률|응답 ?비율|회수율/.test(q)||/왜|이유/.test(q)||yearOf(q)&&yearOf(q)!==2024)return null;const nm=a=>[a,a.replace(/\(.*?\)/,''),(a.match(/\((.*?)\)/)||[])[1],a==='국방부 전체'?'국방부':''].filter(x=>x&&x.length>1),z=OF.rate.map(r=>[r,Math.max(0,...nm(r[0]).filter(x=>q.toLowerCase().includes(x.toLowerCase())).map(x=>x.length))]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1])[0];if(!z)return null;const[a,n,p]=z[0];
    return{...out('gov',{h:`2024년 ${a} 응답률은 ${p.toFixed(1)}%예요.`,d:`${cm(n)}건이 완료됐어요. 정부 전체 응답률은 41.0%예요.`,b:[[a,p,1,p.toFixed(1)],['정부 전체',41,0,'41.0']],u:'%',more:'기관별 응답률은 2024년 문서만 있어요.',src:'2024 기술보고서 24·25쪽'}),sure:true}};
  // 2020년과 2021년은 우리 데이터에 없지만 공식 보고서에 지수가 있다
  const past=q=>{const y=(q.match(/20(2[01])(?!\d)/)||q.match(/(?<![\d~] ?)(21)년(?! ?(이상|초과|이하|넘|차|미만))/)||[])[1],T=OF.hist;if(!y||!T)return null;const k=/응답률/.test(q)?'응답률':/급여|월급/.test(q)?'급여 만족':/직무|일 ?만족/.test(q)?'직무 만족':/추천/.test(q)?'추천':/조직 ?만족/.test(q)?'조직 만족':/몰입|eei/i.test(q)?'몰입 여건 지수':/상사/.test(q)?'상사 점수':/리더십/.test(q)?'리더십 점수':/성과 ?자신감|pci/i.test(q)?'성과 자신감 지수':/만족|gsi/i.test(q)?'만족 지수':null,v=T[k];if(!v)return null;const u=/지수|점수/.test(k)?'점':'%',i=y==='20'?0:1;
    return{...out('gov',{h:`20${y}년 ${k}${(k.charCodeAt(k.length-1)-0xac00)%28?'은':'는'} ${v[i]}${u}${u==='점'?'이에요':'예요'}.`,d:`2020년부터 차례로 ${v.map(x=>x+u).join(', ')}이에요. 공식 보고서 값이고, 우리 발표는 2022년부터 2024년까지만 분석했어요.`.replace(/%이에요/,'%예요'),b:v.map((x,j)=>[2020+j+'년',x,j===i?1:0,String(x)]),u,more:'공식 보고서는 정수로 반올림해서 보여 줘요.',src:`2024 정부 전체 보고서 ${k==='응답률'?7:/몰입|상사|리더십/.test(k)?9:/자신감/.test(k)?13:11}쪽`}),sure:true}};
  // 발표 자료에서 찾은 답(r)보다 공식 문서가 더 가까우면 바꾼다
  const better=(q,r)=>{if(!OU.length||r.again||r.follow||r.here||r.count||r.gc||r.ask)return r;const b=gnear(q,1)[0];if(!b||b.s<.55&&!GOVW.test(q)&&r.kind!=='none')return r;const s=b.s+(GOVW.test(q)?.12:0),own=r.kind==='none'?(r.sure?.8:.52):r.kind==='off'?.8:r.kind==='num'?(NUMQ.test(q)||METRIC.test(q)&&r.sure?.96:.86):Math.max(r.score||0,.5)+.04;return s>own?gov(b.c,b.s+(GOVW.test(q)?.12:0)):r};
  const route=(q0,slide)=>{const ty=fixTypo(String(q0).normalize('NFC').trim()),q=ty.q;let full=/불만/.test(q)&&/가장|제일/.test(q)&&/질문|문항|항목/.test(q)?'점수가 가장 낮은 질문은?':q,r=mem.length&&/^(음+|어+|그거|그것|저거|이거|그래서|그니까|그러니까|좀 ?더|더)([은는도을를]|요)?[?.! ]*$/.test(q)?askBack(q,mem[mem.length-1]):gFollow(q)||follow(q,slide);
    if(!r)r=wording(q)||rateOf(q)||past(q)||both3(q);
    if(!r&&/응답률|응답 ?비율|답한 ?비율|회수율/.test(q)&&/얼마|몇|[은는이가]?[?]?$/.test(q)&&q.length<=20&&!/고 ?답|왜|기관|부서|낮|높|여성|남성|차이|20(20|21)|계산|공식/.test(q)&&!orgIn(q)){const y=yearOf(q);r={...count(''),h:y?`${y}년에는 설문을 받은 사람의 ${CNT.y[y][2]}%가 답했어요.`:'설문을 받은 사람 중 2022년 35%, 2023년 39%, 2024년 41%가 답했어요.',d:'해마다 조금씩 올랐지만, 절반이 넘는 사람은 답하지 않았어요.',b:[2022,2023,2024].map(k=>[k+'년',CNT.y[k][2],k===(y||2024)?1:0,String(CNT.y[k][2])]),u:'%'}}
    if(!r&&COUNTQ(q))r=count(q,{ask:/야[?]?$|맞|인가|니[?]?$/.test(q)&&!/몇/.test(q)});
    if(!r){const f=fill(q);if(typeof f==='string'){full=f;r=core(f,slide)}else if(f){const fx=tok(q).has('#해결'),lt=[...tok(f.last)].filter(t=>TOPIC.has(t));let x=near(f.join,8).find(x=>x.u.c&&x.u.c!==f.not&&x.s>=.4&&(!fx||x.u.t.includes('#해결')&&lt.some(t=>x.u.t.includes(t))));if(!x&&fx){const c=R.cards.find(c=>c.q.includes('결론이 뭐야'));if(c)x={u:{c},s:.7}}if(x){full=f.join;r={...unit(x),score:x.s,sure:false}}}}
    if(!r&&!mem.length&&DOUBT.test(q)&&q.length<=16)r=out('none',{h:'어떤 내용을 다시 확인할까요?',d:'확인할 숫자나 질문을 함께 적어 주세요.',tips:TIPS,sure:true});
    if(!r){r=better(full,core(full,slide));
      // 짧게 이어 물었는데 가까운 답이 없으면, 엉뚱한 장 대신 앞의 답을 이어서 보여 준다 (사이트에서는 AI가 앞 대화와 함께 읽고 답한다)
      const m=mem[mem.length-1],w=q.replace(/[^가-힣a-zA-Z0-9]/g,'').length;if(m&&m.r.kind!=='none'&&w<=12&&(r.kind==='none'&&!r.sure||!r.sure&&r.kind!=='num'&&(r.score||0)<.62)&&![...tok(q)].some(t=>TOPIC.has(t)&&!['#기준','#비슷비교'].includes(t)&&!tok(m.full).has(t))){if(/몇 ?(%|퍼센트|프로|점|배)|얼마|차이|절반|비율|숫자/.test(q)&&/\d/.test(m.r.h+m.r.d)){const z=m.r.orig||m.r;r={...again(m,z.h,z.d),und:`앞에서 물어본 ‘${m.full.replace(/[?.! ]+$/,'')}’의 숫자로 이해했어요.`,sure:false}}else r=askBack(q,m)}else if(!m&&/^(몇 ?(명|개|건|곳|%|퍼센트)|얼마|비율|숫자|차이|점수|누가|어디|언제)[가-힣 ]{0,4}[?.! ]*$/.test(q))r=out('none',{h:'무엇이 궁금한지 조금만 더 알려 주세요.',d:'이런 질문인가요?',tips:['설문에 몇 명이 답했어?','남성은 몇 명이 답했어?','만족은 몇 %야?'],sure:true})}
    r=trend(r,full);if(ty.f.length)r={...r,typo:ty.f.map(([a,b])=>`‘${a}’`+((a.charCodeAt(a.length-1)-0xac00)%28?'을':'를')+` ‘${b}’`+((b.charCodeAt(b.length-1)-0xac00)%28&&(b.charCodeAt(b.length-1)-0xac00)%28!==8?'으로':'로')+' 읽었어요.').join(' ')};
    if(r.kind!=='none'||!mem.length){if(!r.ask)mem.push({q,full,r,org:orgIn(full),said:orgIn(full)||orgIn(r.h)});if(mem.length>KEEP)mem.shift()}return r};
  // AI가 완성한 문장으로 답을 찾는다. 완성된 문장이라 앞 대화로 다시 채우지 않고, 찾은 뒤에만 대화 기억에 넣는다
  const JUDGE=/원인|때문|중요|맞아|맞는|될까|되나|해도 ?돼|안 ?돼|봐도|골라|고르면|괜찮/;
  // '3년 동안 인정은 좋아졌어?'처럼 한 점수의 변화를 물으면 숫자표에서 세 해 값을 바로 준다
  const grow=q=>{if(!/좋아|나빠|나아|올랐|올라|내렸|떨어|늘었|줄었|변했|변화|바뀌|추이/.test(q)||/왜|이유|원인|때문|부서|기관|남성|여성|남자|여자|관리자|실무자|세 |나이|근속|동료|급여|차이/.test(q)||!/3년|세 해|해마다|동안|2022/.test(q))return null;const m=[...new Set((q.match(/성과 ?인정|인정|발언권|공정성/g)||[]).map(x=>/인정/.test(x)?'성과 인정':x))];if(m.length!==1||/만족/.test(q))return null;
    const t=(legacy(m[0]+' 3년 추이',true).a||'').match(/2022년 ([\d.]+)% → 2023년 ([\d.]+)% → 2024년 ([\d.]+)%/);if(!t)return null;const v=t.slice(1).map(Number),up=v[0]<v[1]&&v[1]<v[2],dn=v[0]>v[1]&&v[1]>v[2],w=m[0]+((m[0].charCodeAt(m[0].length-1)-0xac00)%28?'은':'는');
    const r={...out('num',{h:up?`네, ${w} 3년 동안 해마다 올랐어요.`:dn?`${w} 3년 동안 해마다 내려갔어요.`:`${w} 3년 동안 오르내렸어요.`,d:`2022년 ${t[1]}% → 2023년 ${t[2]}% → 2024년 ${t[3]}%예요.`,b:v.map((x,i)=>[2022+i+'년',x,i===2?1:0,t[i+1]]),u:'%',s:null}),sure:true};mem.push({q,full:q,r});return r};
  const solve=(q,full,slide)=>{const keep=mem,kl=last;mem=[];last=null;legacy.back(null);let r;try{r=grow(full)||route(full,slide);
      // 판단을 묻거나 준비된 질문과 똑같지 않으면, 준비된 답을 바로 내보내지 않고 근거로만 써서 AI가 질문에 맞게 답한다
      if(r.sure&&r.kind==='card'&&!r.here&&!r.step&&((r.score||0)<.92||JUDGE.test(full)))r={...r,sure:false}}finally{const m=mem[0];mem=keep;if(m&&r&&r.kind!=='none'){m.q=q;m.full=full;mem.push(m);if(mem.length>KEEP)mem.shift()}else last=kl}return r};
  const snap=()=>[mem.slice(),last,legacy.keep()],back=s=>{mem=s[0];last=s[1];legacy.back(s[2])};
  // 무슨 뜻인지 애매하면 앞의 답을 되풀이하지 않고 되묻는다. 사이트에서는 AI가 앞 대화와 함께 먼저 읽는다
  const askBack=(q,m)=>{const me=(m.full.match(METRIC)||[])[0],t=m.r.count?['그중 남성은 몇 명이야?','2022년은 몇 명이야?','응답률은?']:m.r.gc?[`${gn(m.r.gc.g)} 만족은 몇 %야?`,'2022년은?','나머지는?']:m.r.kind==='num'&&me?[`남성 ${me}은?`,`2022년 ${me}은?`,'확실해?']:m.r.card?[...m.r.card.q.filter(x=>x!==m.full).slice(0,2),'근거는?']:TIPS;return out('none',{h:`‘${q.replace(/[?.! ]+$/,'')}’만으로는 무엇을 묻는지 모르겠어요.`,d:`방금 이야기한 ‘${m.full.replace(/[?.! ]+$/,'')}’에 이어서 묻는 건가요? 이런 뜻이면 눌러 주세요.`,tips:t,ask:true,sure:false})};
  // 연도를 말하지 않은 숫자 질문에는 2024년만 말하지 않고 3년 흐름을 함께 붙인다
  const trend=(r,full)=>{if(r.kind!=='num'||r.count||r.gc||r.again||yearOf(full)||/→/.test(r.h+r.d)||!/2024년/.test(r.h)||/곳|부서|기관|가장|제일|차이|순위/.test(full)||orgIn(full))return r;const k=legacy.keep();let t='';try{const hm=(r.h.match(/^2024년 (?:에 )?(.+?)(?:은|는) /)||[])[1],x=legacy((hm&&METRIC.test(hm)?hm.replace(/ 전체$/,''):full.replace(/[?.! ]+$/,''))+' 3년 추이',true);if(x&&/→/.test(x.a)&&x.a.includes('2024년'))t=yo(x.a).split(/(?<=요\.)\s+/)[0]}catch{}legacy.back(k);return t?{...r,d:(r.d+' '+t).trim()}:r};
  // ‘남성과 여성의 만족 차이’에서 ‘성과’, ‘성과 … 차이’로 잘못 읽지 않게 조사 ‘과’를 떼어 둔다
  const core=(q0,slide)=>{let q=String(q0).normalize('NFC').trim().replace(/([남여])성과(?= )/g,'$1성,');const bare=q.replace(/[?.!\s~]/g,'');
    // 'Step 0을 간추려 설명해줘'처럼 한 단계나 발표 전체를 통째로 물으면 그 요약을 준다. 다른 주제가 섞이면 아래에서 찾는다
    {const st=/(?:step|스[텝탭]|단계)\s*([0-3])|([0-3])\s*단계/i,m=q.match(st),all=!m&&/전체|전부|처음부터|발표/.test(q)&&/간추|요약|정리|설명|줄여/.test(q),left=q.replace(st,'').replace(/간추려|간추린|간추|요약|정리|설명|소개|알려|말해|내용|전체|전부|처음부터|끝까지|발표|부분|단계|간단히|간단하게|간략하게|간략히|짧게|쉽게|자세히|자세하게|줄여서?|한번|다시|어떤|무슨|무엇|무얼|뭐|뭘|했는지|했어|했나|한 ?일|하는|한|해|줄래|주세요|줘|좀|대해서?|에서|이야|인지|인가|야|거|것|을|를|은|는|이|가|의|에|요|지|\d+ ?줄로?|[\s?.!,~]/g,'');
      if((m||all)&&!left){const c=card.get('T'+(m?20+ +(m[1]||m[2]):24));if(c){last={q,slide:c.s||null,card:c,k:'c'};return out('card',{...pack(c),score:1,sure:true,step:true})}}}
    const fin=(r,k)=>{r.sure=r.kind==='off'||r.kind==='num'&&!/거야|거잖|잖아|아닐까|아냐|아니야|데도|아도|어도|줘도|해도|봐도|는데|하면|으면|왜|이유|까닭|해야/.test(q)&&(NUMQ.test(q)||/어떻게 ?(돼|되|나)|각각|어때/.test(q)&&METRIC.test(q)&&!!gOf(q)||q.replace(/[^가-힣]/g,'').length<=9)||!r.guess&&k==='c'&&r.kind==='card'&&(r.here||(r.score||0)>=.7);if(r.kind!=='none')last={q,slide:r.s||null,card:r.card||null,k};return r};
    // 지금 보는 장이나 앞 답을 가리키는 짧은 질문
    if(POINT.test(q)&&bare.length<=22&&slide&&(/설명|뭐|무슨|뜻|의미|요약|쉽게|알려|말해|결론|읽|핵심/.test(q)||bare.length<8)){const c=card.get(slide);if(c)return fin(out('card',{...pack(c),here:true}),'c');const d=doc.get(slide);if(d)return fin(out('doc',{h:d.t,d:first(d.x),s:slide}),'c')}
    if(SHORT.test(q)&&bare.length<=14){const base=last&&last.card||slide&&card.get(slide);if(/^(왜|이유)/.test(q)){const t=card.get('T14');return out('card',{...pack(t),h:'왜 그런지는 이 자료로 알 수 없어요.',s:last&&last.slide||t.s,follow:true})}if(base)return out('card',{...pack(base),again:true})}
    for(const[re,m]of OUT)if(re.test(q)&&!(/이직|퇴사/.test(q)&&/왜 ?(뺐|빼|제외)/.test(q)))return out('none',{h:m,d:'이런 것을 물어보세요.',tips:TIPS,sure:true});
    const nb=near(q);{const i=nb.findIndex(x=>x.u.c);if(i>0&&nb[0].u.o&&nb[0].s<.9&&nb[i].s>=nb[0].s*.8&&nb[i].h>=nb[0].h)nb.unshift(nb.splice(i,1)[0])}const seen=new Set(),cand=nb.filter(x=>{const k=x.u.c?x.u.c.s:x.u.x?x.u.x.s:'';if(x.s<.27||!k||seen.has(k))return false;seen.add(k);return true}).slice(0,3).map(x=>x.u.q);const b=nb[0],L=legacy(q,true),num=L.kind==='숫자표',off=L.kind==='없음',nameHit=num&&(ORG.some(n=>q.toLowerCase().includes(n))||/\b(?!roc|auc|fevs|opm|ai|step|mz|mbti|f1|q\d)[a-z]{2,5}\b/i.test(q)||!tok(q).has('#결재')&&/(부서|기관|팀)/.test(q)&&/가장|제일|꼴찌|최하위|최악|\d ?(곳|위)/.test(q)&&!/때문|으로 ?고르|찾/.test(q)),wantNum=NUMQ.test(q),why=WHY.test(q)&&!/(관리자|실무자|남|여).{0,12}누가 ?더/.test(q);
    const cs=b?b.s:0,isC=b&&b.u.c,N=()=>fin(numOut(L),'n'),C=()=>fin({...unit(b),score:cs},'c'),G=()=>fin({...unit(b),guess:b.u.q},'c');
    // 하나의 숫자를 물으면 숫자표, 둘을 엮거나 뜻·이유·만약을 물으면 설명
    const T0=tok(q),tp=[...T0].filter(t=>TOPIC.has(t)),grp=/여성|남성|여자|남자|여직원|남직원|남녀|관리자.{0,8}실무자|흑인|백인|아시아|인종|장애|군 ?경력|히스패닉|근속|40세/.test(q);
    const link=/높지만|좋지만|만족하지만|거야|거잖|잖아|거 ?아니|데도|아도|어도|줘도|해도|봐도|는데|인데|한데|은데|이면|하면|으면|니까|사람은 다|소용/.test(q),rel=!(grp&&tp.length<2&&!link)&&(tp.length>=2||(why||link)&&(tp.length>=1||cs>=.6)||isC&&cs>=.82&&b.h>=2&&!wantNum);
    const tiny=q.replace(/[^가-힣]/g,'').length<=9&&!why&&!link;
    if(num&&/몇 ?(%|퍼센트|프로)/.test(q)&&!why&&!link&&tp.length<2&&!(T0.has('#급여')||T0.has('#저성과동료')||T0.has('#그대로'))&&L.a.includes('%'))return N();
    if(isC&&cs>.9&&!(grp&&num))return C();
    if(L.kind==='못 찾음'&&!tp.length){const k=[...T0].filter(t=>t[0]!=='~'),un=k.filter(t=>!df.get(t)).length;if(un&&un>=k.length-un&&cs<.42)return none(cand)}
    {const o=[...new Set(ORG.filter(n=>q.toLowerCase().includes(n)))].filter((n,_,a)=>!a.some(m=>m!==n&&m.includes(n)));const cc=R.cards.map(c=>c.h+c.d),nn=[...new Set(q.match(/[가-힣]{2,}(국|실|청|처|부|사령부)(?=이랑|랑|과|와|하고|의|은|는|이|가| |$)/g)||[])];if(nn.length>1){const i=cc.findIndex(t=>nn.every(n=>t.includes(n)));if(i>=0&&!/만족|발언권|인정|소통|공정/.test(q))return fin(out('card',{...pack(R.cards[i]),score:1}),'c')}
      if(o.length>1&&!/만족|발언권|인정|소통|공정/.test(q)){const c=R.cards.find(c=>o.every(n=>(c.h+c.d).includes(n)));if(c)return fin(out('card',{...pack(c),score:1}),'c')}}
    if(num&&nameHit&&!(isC&&cs>.75))return N();
    if(off&&cs<.75&&!(tp.length&&T0.has('#급여')&&link))return fin(numOut(L),'n');
    if(num&&!rel&&(wantNum||tiny||grp||cs<.6))return N();
    if(num&&wantNum&&!why&&!link&&!(isC&&cs>=.6))return N();
    if(L.kind==='짧은 답'&&!(isC&&(cs>=.55||rel&&cs>=.42)))return fin({...short(L),score:cs},'c');
    if(b&&cs>=.5)return C();
    if(num&&wantNum&&!/중요|영향/.test(q)&&!link)return N();
    if(b&&cs>=.42)return G();
    if(num&&!why)return N();
    return none(cand)};
  const none=tips=>out('none',{h:tips.length?'딱 맞는 답을 찾지 못했어요.':'이 질문의 답은 분석 자료에 없어요.',d:tips.length?'혹시 이런 질문인가요?':'이런 것을 물어보세요.',tips:tips.length?tips:TIPS});
  const TIPS=['결론이 뭐야?','급여와 인정 중에 뭐가 더 중요해?','만족이 가장 낮은 부서는?'];
  const first=t=>t.split(/(?<=[.?!])\s+/).slice(0,3).join(' ');
  const short=L=>{const t=yo(L.easy||L.a),p=t.split(/(?<=[다요]\.)\s+/),o=R.old.find(x=>x.id===L.id&&yo(L.a).startsWith(x.a.slice(0,12)));return out('old',{h:p[0],d:p.slice(1).join(' '),s:o&&(pageOf(o.q[0])||{}).s||null,more:yo([L.a,L.sub].filter(Boolean).join(' '))})};
  const pack=c=>({h:c.h,d:c.d,c:c.c||'',b:c.b,u:c.u,s:c.s,card:c});
  const unit=b=>{const u=b.u;if(u.c)return out('card',pack(u.c));if(u.x){const p=u.x.a.split(/(?<=[다요]\.)\s+/);return out('qa',{h:p[0],d:p.slice(1).join(' '),s:u.x.s,card:card.get(u.x.s)||null})}const p=u.o.e.split(/(?<=[다요]\.)\s+/);return out('old',{h:p[0],d:p.slice(1).join(' '),s:(pageOf(u.o.q[0])||{}).s||null,more:u.o.a})};
  const yo=t=>t.replace(/있습니다/g,'있어요').replace(/없습니다/g,'없어요').replace(/않습니다/g,'않아요').replace(/높습니다/g,'높아요').replace(/낮습니다/g,'낮아요').replace(/작습니다/g,'작아요').replace(/많습니다/g,'많아요').replace(/큽니다/g,'커요').replace(/했습니다/g,'했어요').replace(/렸습니다/g,'렸어요').replace(/랐습니다/g,'랐어요').replace(/었습니다/g,'었어요').replace(/([가-힣%p)’”])입니다/g,(m,a)=>a+(/[%p)]/.test(a)||(a.charCodeAt(0)-0xac00)%28===0?'예요':'이에요')).replace(/됩니다/g,'돼요').replace(/합니다/g,'해요').replace(/나뉩니다/g,'나뉘어요').replace(/같은 수준이에요/g,'같은 수준이에요');
  // 숫자표 답: 첫 문장이 결론, 비율이 두 개 이상이면 막대로도 보여 준다
  const numOut=L=>{const p=yo(L.a).split(/(?<=요\.)\s+/),o=out(L.kind==='없음'?'off':'num',{h:p[0],d:p.slice(1).join(' '),more:[yo(L.sub||''),L.base?'기준: '+L.base:''].filter(Boolean).join('\n'),id:L.id,s:null});
    const m=[...L.a.matchAll(/([가-힣A-Za-z0-9~()·‘’ ]{2,30}?)[은는이가]? (\d+(?:\.\d)?)%(?!p)/g)].map(x=>[x[1].replace(/^.*(입니다|에|중|은|는|로)\s+/,'').replace(/^[와과] /,'').replace(/^(20\d\d년|답한 사람 중) ?(?=\S)/,'').replace(/의 .*$/,'').trim(),+x[2],0,x[2]]).filter(x=>x[0].length>1&&x[0].length<=16);if(m.length>=2&&m.length<=6&&new Set(m.map(x=>x[0])).size===m.length){o.b=m;o.u='%'}return o};
  // ---- AI에게 줄 근거 모으기 ----
  const evidence=(q,r,slide)=>{const ids=[],add=s=>{if(s&&(doc.has(s)||card.has(s)||kit.gov.has(s))&&!ids.includes(s))ids.push(s)};add(r&&r.g);add(r&&r.kind!=='num'&&r.card&&r.card.id);add(r&&r.s);if(slide&&(r&&r.here||POINT.test(q)))add(slide);const go=gnear(q,2).filter(x=>x.s>=(GOVW.test(q)?.3:.42));for(const x of go)add(x.c.id);for(const x of near(q,14)){if(ids.length>4)break;const k=x.u.c?x.u.c.id:x.u.x?x.u.x.s:(pageOf(x.u.o.q[0])||{}).id;add(k)}for(const x of pages(q,2))add(x.s);return ids.slice(0,6)};
  const name=s=>kit.name(s);
  const kit=chatKit(R);
  return{route,solve,snap,back,memory:()=>mem.map(x=>({q:x.q,a:(x.r.h+' '+x.r.d).slice(0,300)})),near,gnear,pages,evidence,name,card,doc,reset,tok,kit}
}
if(typeof module!=='undefined')module.exports=chatEngine;
