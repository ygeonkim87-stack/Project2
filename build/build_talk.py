# -*- coding: utf-8 -*-
import pandas as pd, json
W="/Volumes/WD/Ai /프로젝트 2/Step1_문제발견/결과표/"
T=pd.read_csv(W+'1_문항별_격차_3개년.csv'); R=pd.read_csv(W+'3_부서별_격차와_만족_123곳.csv'); M=pd.read_csv(W+'6_회귀_관리자효과.csv'); O=pd.read_csv(W+'4_순위겹침.csv'); C=pd.read_csv(W+'5_상관.csv')
lab={'Q25':'내가 부서 결정에 영향을 줄 수 있다','Q17':'성과 차이를 의미 있게 인정한다','Q88':'조직에 강한 애착을 느낀다','Q36':'건강·안전 위험에서 보호받는다','Q67':'업무 결정 참여에 만족한다','Q35':'좋은 결과를 낸 직원이 인정받는다','Q45':'편애·자의적 조치를 용인하지 않는다','Q72':'조직에 전반적으로 만족한다','Q47':'설문 결과가 개선에 쓰일 것이라 믿는다'}
t=T[(T['범위']=='전체')&T['3년공통']].set_index(['문항','연도'])
trend=[dict(q=q,l=lab[q],y=[[y]+[round(float(t.loc[(q,y),k]),1) for k in ('실무자','관리자','격차')] for y in (2022,2023,2024)]) for q in ('Q25','Q17','Q88')]
rank=[dict(q=q,l=lab[q],g=[round(float(t.loc[(q,y),'격차']),1) for y in (2022,2023,2024)],o=[round(float(t.loc[(q,y),'오즈비']),2) for y in (2022,2023,2024)],r=int(t.loc[(q,2024),'격차_순위']),k=int(t.loc[(q,2024),'로짓격차_순위'])) for q in ('Q25','Q17','Q88','Q67','Q35','Q36','Q45','Q72','Q47')]
m=M[M['연도']==2024].set_index(['문항','모형'])
reg=[dict(q=q,l=lab[q],a=round(float(m.loc[(q,'보정 전'),'계수']),1),b=[round(float(m.loc[(q,'같은 조직+인구통계'),k]),1) for k in ('계수','하한','상한')],c=round(float(m.loc[(q,'미상 포함'),'계수']),1)) for q in ('Q25','Q17','Q88','Q45','Q47','Q72')]
ko={'SZ13':'사회보장청 심리운영','CM03':'인구조사국','SZ02':'사회보장청 운영부문','SZ15':'사회보장청 분석·감독','CM14':'특허상표청','SB29':'중소기업청 자금지원실','DL06':'산업안전보건청(OSHA)','TRAJ':'통화감독청','IN17':'인디언교육국','DD12':'국방 방첩보안국','DJBP':'연방교정국','SZ04':'사회보장청 인사부문','DD34':'국방 매점국','DD16':'국방부 교육활동기관','NV60':'해군 함대전력사령부','DD60':'국방보건국','AF0M':'공군 예비군사령부','HS02':'관세국경보호청','NV70':'해군 태평양함대사령부','SZ01':'사회보장청 예산부문','DD07':'국방군수국','HS14':'교통안전청(TSA)','DJIR':'이민심사국(법무부)','HS06':'이민세관단속국(ICE)','IN06':'국립공원관리청','AG05':'산림청','AR2A':'육군 사이버사령부','IN03':'인디언사무국','DJFB':'연방수사국(FBI)','NV52':'해군 시설사령부','DL04':'광산안전보건청','HE08':'인디언보건청','NV27':'해군부 기타 조직','IN01':'토지관리국','AFGS':'공군 지구권타격사령부','HS12':'비밀경호국','AF4G':'우주군','AGFP':'농무부 농업생산·보전 부문'}
g31=set(R.nlargest(31,'격차')['부서']); s31=set(R.nsmallest(31,'Q72')['부서'])
dep=[[r['부서'],ko.get(r['부서']) or r['이름'],round(r['격차'],1),round(r['Q72'],1),(1 if r['부서'] in g31 else 0)+(2 if r['부서'] in s31 else 0),round(r['Q47'],1),r['n_실무자'],r['n_관리자'],round(1.96*r['격차_SE'],1),r['이름']] for _,r in R.iterrows()]
cnt=[sum(d[4]==k for d in dep) for k in range(4)]; print('구분별 수 (둘다아님,격차만,불만만,둘다)',cnt)
ov=[dict(k=int(r.K),q=r['기준'],n=int(r['겹침']),e=round(r['우연기대'],1)) for _,r in O.iterrows()]
c=C[C.Y=='Q72'].set_index('X'); cor=[['관리자–실무자 격차 (Q25)',round(float(c.loc['격차','r']),2)],['실무자가 느끼는 결정 영향력 (Q25)',round(float(c.loc['Q25_실무자','r']),2)],['실무자가 느끼는 성과 인정 (Q17)',round(float(c.loc['Q17','r']),2)]]
V=pd.read_csv(W+'7_합본_회귀_부서123곳.csv'); mm=V.set_index(['문항','연도','대상'])
regy={q:[[y]+[round(float(mm.loc[(q,y,'미상 포함'),k]),1) for k in ('그냥비교','맞춘뒤','하한','상한')]+[int(mm.loc[(q,y,'미상 포함'),'답변수']),round(float(mm.loc[(q,y,'모두 답한 사람'),'맞춘뒤']),1)] for y in (2022,2023,2024)] for q in ('Q25','Q17','Q88','Q45','Q72','Q47','Q50','Q44')}
lis=[[y]+[round(float(t.loc[('Q50',y),k]),1) for k in ('실무자','관리자','격차')]+[round(float(t.loc[('Q50',y),'오즈비']),2)] for y in (2022,2023,2024)]
D=json.dumps(dict(lis=lis,regy=regy,trend=trend,rank=rank,reg=reg,dep=dep,ov=ov,cor=cor,cnt=cnt),ensure_ascii=False,separators=(',',':'))
print(json.dumps(rank,ensure_ascii=False)); print(json.dumps(reg,ensure_ascii=False)); print(cor)
h=open('talk_tpl.html').read(); assert h.count('/*STEP0*/')==1; h=h.replace('/*STEP0*/',open('block0.js').read()); assert h.count('/*CHANGES*/')==1; h=h.replace('/*CHANGES*/',open('changes.js').read()); assert h.count('/*DATA*/')==1
h=h.replace('/*DATA*/','const D='+D+';')
# 챗봇: 챗봇_RAG 폴더의 최신 자료를 발표 파일 안에 넣는다
import re
G='/Volumes/WD/Ai /프로젝트 2/챗봇_RAG/'; keep=('id','title','text','caution','source','screen','questions','keywords')
rag=[{k:v for k,v in json.loads(x).items() if k in keep} for x in open(G+'RAG_데이터.jsonl')]
slides=set(re.findall(r"[,{]t:'((?:[^'\\\\]|\\\\.)*)'",h))|{x.replace("\\'","'") for x in re.findall(r"[,{]t:\"([^\"]*)\"",h)}
miss={d['screen'] for d in rag if d['screen'] and d['screen'] not in slides}; print('챗봇 자료',len(rag),'발표에 없는 장 제목',miss)
body=json.dumps(dict(rules=open(G+'답변규칙.md').read(),data=rag,table=json.load(open(G+'답변표.json')),qa=json.load(open(G+'짧은답.json'))),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
js=''.join(open(G+n).read().split("if(typeof module")[0]+'\n' for n in ('검색.js','답.js'))+open('chat.js').read()
for a,b in (('/*CHATCSS*/',open('chat.css').read()),('<!--CHATHTML-->',open('chat.html').read().replace('/*RAGDATA*/',body)),('/*CHATJS*/',js)): assert h.count(a)==1,a; h=h.replace(a,b)
open('talk.html','w').write(h)
