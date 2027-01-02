# -*- coding: utf-8 -*-
import pandas as pd, json
W="../Step1_문제발견/결과표/"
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
# Step 2 숫자는 결과표에서 바로 가져온다
U="../Step2_성과관리/결과표/";rd=lambda n:pd.read_csv(U+n+'.csv',encoding='utf-8-sig');Y=(2022,2023,2024);n1=lambda v:round(float(v)+1e-9,1);n2=lambda v:round(float(v),2)
a=rd('1_저성과자_이후').set_index(['대상','연도']);b=rd('2_방치여부별_긍정률').set_index(['대상','문항','연도']);o=rd('9_한가지만_고른사람').set_index(['답','연도']);x=rd('4_내인정x조직인정').set_index(['대상','나는인정','조직은구별','연도']);v=rd('5_회귀').set_index(['문항','모형','연도']);h6=rd('6_부서123곳_실무자');pk=rd('10_고르기_비교')
two=lambda g,q,y:[n1(b.loc[(g,q,y),k]) for k in('방치','방치아님','차이')]
t6=set(h6.nlargest(31,'방치').level1);nm6={r[0]:r[1] for r in dep};gp=lambda g,y:n1(100*x.loc[(g,1,0,y),'비중']/(x.loc[(g,1,0,y),'비중']+x.loc[(g,1,1,y),'비중']))
KM=pd.read_csv('../챗봇_RAG/부서_한글이름.csv',dtype=str,encoding='utf-8-sig').set_index('코드')['한글이름']
M1='인적사항·직급·조직';WHO3=('전체','실무자','관리자');ON=['남아서 나아졌다','저성과자가 없다','내보냈다','스스로 떠났다','남아서 그대로다'];CR=[(1,1,'둘 다 그렇다'),(1,0,'내 인정만'),(0,1,'조직의 인정만'),(0,0,'둘 다 아니다')]
s2=dict(q16={k:[n1(a.loc[('전체',y),c]) for y in Y] for k,c in dict(stay='방치_모름제외',none='없음',better='나아짐',removed='내보냄',left='스스로떠남').items()},
 q16g=[[g+' ('+l+')',[n1(a.loc[(g,y),c]) for y in Y]] for g in WHO3 for l,c in(('모름 제외','방치_모름제외'),('모름 포함','방치_모름포함'))]+[[g+' (모름 비율)',[n1(a.loc[(g,y),'모름']) for y in Y]] for g in WHO3],
 two={q:[[y]+two('전체',q,y) for y in Y] for q in('Q17','Q45','Q69','Q72','Q88','Q52','Q47')},twog=[[g]+two(g,'Q17',2024) for g in WHO3],
 one={k:[n1(o.loc[(k,y),'Q17']) for y in Y] for k in ON},oneT=[[k,int(o.loc[(k,2024),'n'])]+[n1(o.loc[(k,2024),q]) for q in('Q17','Q45','Q69','Q72')] for k in ON+['그대로와 다른 답을 함께 고름']],
 reg={q:[[y,n1(-v.loc[(q,M1,y),'그냥']),n1(-v.loc[(q,M1,y),'맞춘뒤']),n1(-v.loc[(q,M1,y),'상한']),n1(-v.loc[(q,M1,y),'하한']),n1(-v.loc[(q,'+상사 신뢰',y),'맞춘뒤']),int(v.loc[(q,M1,y),'n'])] for y in Y] for q in('Q17','Q45','Q69','Q72','Q88')},
 gap3=[gp('전체',y) for y in Y],gapg=[[g,[gp(g,y) for y in Y]] for g in WHO3],cross=[[n1(x.loc[('전체',i,j,y),'Q72']) for y in Y] for i,j,_ in CR],crossT=[[n]+[n1(x.loc[('전체',i,j,2024),k]) for k in('비중','Q72','Q88','Q45','방치')] for i,j,n in CR],
 dep=[[r.level1,KM[r.level1],n1(r.방치),n1(r.Q72),(1 if r.level1 in t6 else 0)+(2 if r.level1 in s31 else 0),n1(r.모름),n1(r.Q17)] for r in h6.itertuples()],pick=[[f'{r.단위} ({r.고른수}곳씩)',int(r.겹침),n1(r.우연)] for r in pk.itertuples()])
q11=rd('11_동료의답_회귀');pg=rd('12_동료의답_네묶음');sn=rd('13_숨은원인').set_index('연도');st=rd('14_부서_안정성');cg=pd.read_csv(U+'16_기관30곳_변화.csv',encoding='utf-8-sig',keep_default_na=False);c18=rd('18_변화_요약').iloc[0]
AGN={'AF': '공군', 'AG': '농무부', 'AM': '국제개발처', 'AR': '육군', 'CM': '상무부', 'CU': '신용협동조합감독청', 'DD': '국방부 직할기관', 'DJ': '법무부', 'DL': '노동부', 'DN': '에너지부', 'DR': '연방에너지규제위원회', 'ED': '교육부', 'EE': '고용기회평등위원회', 'EP': '환경보호청', 'FT': '연방거래위원회', 'GS': '연방조달청', 'HE': '보건복지부', 'HS': '국토안보부', 'HU': '주택도시개발부', 'IN': '내무부', 'NF': '국립과학재단', 'NQ': '국립문서기록관리청', 'NU': '원자력규제위원회', 'NV': '해군', 'OM': '인사관리처', 'SB': '중소기업청', 'ST': '국무부', 'SZ': '사회보장청', 'TD': '교통부', 'TR': '재무부'}
def pv(q):
    t=q11[(q11.문항==q)&(q11.대상=='그대로를 고르지 않은 사람')].set_index('비교');a,b=t.loc['부서끼리'],t.loc['같은 기관 안의 부서끼리'];return [n1(-a.동료10p당),n1(-a.상한),n1(-a.하한),n1(-b.동료10p당)]
s2.update(peer=[[r.묶음+f' ({r.최소:.0f}~{r.최대:.0f}%)',n1(r.Q17),n1(r.Q45),n1(r.Q72),int(r.n)] for r in pg.itertuples()],pr={q:pv(q) for q in('Q17','Q45','Q69','Q72','Q88')},
 sens=[[n1(abs(sn.loc[y,k])) for y in Y] for k in('그냥맞춘값','1배','2배','3배')],rv=[n1(sn.loc[y,'필요한힘']) for y in Y],
 st=[[KM[r.level1],n1(r.그대로),n1(r.만족),[n1(r.그대로_하한),n1(r.그대로_상한)],[n1(r.만족_하한),n1(r.만족_상한)],n1(r.든비율)] for r in st.itertuples()],
 chg=[[AGN[r.agency],n1(r.그대로변화) if r.그대로변화>0 else -n1(-r.그대로변화),n1(r.만족변화) if r.만족변화>0 else -n1(-r.만족변화),n1(r.그대로22),n1(r.그대로24),n1(r.만족22),n1(r.만족24)] for r in cg.itertuples()],
 ch3=[(lambda v:n1(v) if v>0 else -n1(-v))(cg.만족변화.iloc[i:i+10].median()) for i in(0,10,20)])
R1=lambda v:n1(abs(float(v)));f20={y:rd(f'20_같은응답자_회귀_{y}').query("모형=='missing'").set_index('문항') for y in Y};d23=rd('23_성과인정_답의_분포').set_index(['집단','연도']);h25=rd('25_동료가_어떻게_됐나_5개질문');t28=rd('28_의사결정나무').query('깊이==2').set_index(['노드','자료']);f19=rd('19_내인정_만족자_2024').set_index(['내인정','집단']);m26=rd('26_모델비교_2024평가').set_index('모델');c27=rd('27_표준화계수').set_index('자료');r29=rd('29_부서고르기_ROC').set_index('신호')
s2.update(lk=[[g,[[y]+[n1(d23.loc[(g,y),k]) for k in('아니다','보통','그렇다')] for y in Y]] for g in('다른 답','그대로')],h5=[[[r.집단,[n1(getattr(r,q)) for q in('Q17','Q45','Q69','Q72','Q88')]] for r in h25[h25.연도==y].itertuples()] for y in Y],
 fr=[[n,[[R1(f20[y].loc[q,'차이']),R1(f20[y].loc[q,'상한']),R1(f20[y].loc[q,'하한'])] for y in Y]] for n,q in(('성과 인정','Q17'),('공정성','Q45'),('내가 받는 인정','Q69'),('조직 만족','Q72'),('애착','Q88'))],dd=[R1(f20[y].loc['Q17-Q69','차이']) for y in Y],
 rr=[[int(r.연도),n1(r.그대로),n1(r.다른답),n1(r.배수),n1(r.하한),n1(r.상한)] for r in rd('24_부서를_낮게_본_비율_배수').itertuples()],fo=[[k,n1(f19.loc[(k,'그대로'),'아니다']),n1(f19.loc[(k,'다른 답'),'아니다'])] for k in('4점','5점')],
 tr=[[n1(t28.loc[(i,str(y)),'만족']) for y in Y]+[n1(t28.loc[(i,'2024'),'비중'])] for i in range(7)],cf=[[n,[n2(c27.loc[str(y),k]) for y in Y]] for n,k in(('내가 받는 인정','Q69'),('공정성','Q45'),('우리 부서의 인정','Q17'),('‘그대로’라고 답함','그대로'))],
 md=[[n,n2(m26.loc[k,'AUC'])] for n,k in(('로지스틱 회귀','로지스틱 회귀'),('의사결정나무 (깊이 2)','의사결정나무 깊이 2'),('랜덤포레스트','랜덤포레스트 300그루'))],mt=[[k,round(float(r.AUC),3)]+[n1(100*r[c]) for c in('정밀도','재현율','F1','정확도')] for k,r in m26.iterrows()],
 rc=[[n,int(r29.loc[k,'찾은곳']),n2(r29.loc[k,'AUC'])] for n,k in(('직급 차이','직급차이'),('‘그대로’','그대로'),('성과 인정','성과인정'))],roc=json.load(open(U+'29_부서고르기_ROC곡선.json')))
py={y:rd(f'30_급여와인정_{y}').set_index(['급여만족','성과인정']) for y in Y};pr={y:rd(f'31_급여와인정_회귀_{y}').set_index(['결과','비교']) for y in Y};c32=rd('32_급여를_넣은_표준화계수').set_index('연도')
s2.update(pay=[[[n1(py[y].loc[(a,b),'조직만족']) for b in('낮음','높음')] for a in('높음','낮음')] for y in Y],payT=[[a,b,n1(py[2024].loc[(a,b),'비중']),n1(py[2024].loc[(a,b),'조직만족']),n1(py[2024].loc[(a,b),'애착']),int(py[2024].loc[(a,b),'n'])] for a in('높음','보통','낮음') for b in('높음','보통','낮음')],
 payR=[[k,[[n1(pr[y].loc[('Q72',n),c]) for c in('차이','하한','상한')] for y in Y]] for k,n in(('인정','성과 인정 높음-낮음'),('급여','급여 만족 높음-낮음'))],cf5=[[n,[n2(c32.loc[y,k]) for y in Y]] for n,k in(('내가 받는 인정','Q69'),('공정성','Q45'),('급여 만족','Q71'),('우리 부서의 인정','Q17'),('‘그대로다’라고 답함','그대로'))])
ad={y:pd.read_csv('../Step2_성과관리/결과표/33_조건추가_%d.csv'%y,encoding='utf-8-sig').set_index(['질문','모델']) for y in Y}
s2['adj']=[[n,[[n1(-ad[y].loc[(q,m),'차이']) for m in('기본','조건을 모두 추가, 빈칸 포함')] for y in Y]] for n,q in(('성과 인정','Q17'),('공정성','Q45'),('조직 만족','Q72'),('내가 받는 인정','Q69'),('애착','Q88'))]
# Step 3 숫자
U3="../Step3_일하는과정/결과표/";r3=lambda n:pd.read_csv(U3+n+'.csv',encoding='utf-8-sig')
v1=r3('1_비율').set_index(['연도','대상','문항']);v2=r3('2_자율성x승인').set_index(['연도','대상','자율성','승인']);v3=r3('3_회귀').set_index(['연도','문항','모델']);v5=r3('5_업무량도_함께').set_index(['연도','대상','업무량','승인']);v6=r3('6_허가없이결정').set_index(['연도','허가없이결정']);v10=r3('10_모델비교_2024평가').set_index(['입력','모델']);v11=r3('11_표준화계수').set_index(['입력','학습']);v13=r3('13_부서_임계값').query("질문=='승인 절차'").set_index('기준미만');v14=r3('14_부서만족_예측오차').set_index('입력');v17=r3('18_같은사람_조건추가_소통까지');v19=r3('19_표준화계수_소통까지');dp=r3('7_부서123곳_실무자').sort_values('Q41');ch=r3('9_기관30곳_변화').sort_values('Q41');fr3=r3('16_안정성');fr3.columns=['c','v']
B3=('좋음','보통','나쁨');YY=(2023,2024);G3=lambda a,c,q:n1(v2.loc[(2024,'전체',a,c),q]);ko.update({'GS01':'조달청 연방조달국','DD27':'미사일방어청','CM09':'해양대기청(NOAA)','HE02':'아동가족청','CM06':'국제무역청','DN02':'에너지부 기반시설 차관실','IN05':'지질조사국','NV25':'해군 시설공병사령부','TD01':'교통부 장관실','DD01':'국방부 워싱턴본부지원국','HSCI':'사이버·인프라보안청'})
st3=set(fr3[fr3.v>=.95].c);LL={r.level1:(1 if r['낮은31_Q41'] else 0)+(2 if r['낮은31_Q72'] else 0) for _,r in dp.iterrows()};six=[('내가 받는 인정','내 인정'),('공정성','공정성'),('업무 결재','승인 절차'),('업무량','업무량'),('자율성','자율성'),('부서의 인정','부서의 인정')]
nm3={'업무 결재':'Q41','자율성':'Q13','업무량이 적당하다':'Q5'};q3n=lambda t,c:[n1(v1.loc[(2024,c,t),'그렇다'])]
s3=dict(r=dict(Q13=[n1(v1.loc[(y,'전체','Q13'),'그렇다']) for y in YY],Q41=[n1(v1.loc[(y,'전체','Q41'),'그렇다']) for y in YY],Q41n=n1(v1.loc[(2024,'전체','Q41'),'아니다'])),
 rate=[[n,n1(v1.loc[(2023,'전체',q),'그렇다'])]+[n1(v1.loc[(2024,'전체',q),k]) for k in('그렇다','보통','아니다')] for n,q in(('일하는 방식을 스스로 정한다 (Q13)','Q13'),('허가 없이 결정할 수 있다 (Q14)','Q14'),('결재 절차가 일을 제때 끝내게 해 준다 (Q41)','Q41'),('업무량이 적당하다 (Q5)','Q5'),('새 아이디어를 업무에 반영한다 (Q30)','Q30'))],
 g9=[[[G3(a,c,'Q72'),G3(a,c,'비중')] for c in B3] for a in B3],full=[[{'좋음':'높음','보통':'보통','나쁨':'낮음'}[a],{'좋음':'원활','보통':'보통','나쁨':'원활하지 않음'}[c]]+[G3(a,c,q) for q in('비중','Q72','Q88','Q30')]+[int(v2.loc[(2024,'전체',a,c),'n'])] for a in B3 for c in B3],
 adj=[[[n1(r.차이),None if pd.isna(r.하한) else n1(r.하한),None if pd.isna(r.상한) else n1(r.상한)] for r in v17[v17.연도==y].itertuples()] for y in YY],
 c4=[[r.질문,[n2(r[3]),n2(r[4])]] for r in v19[v19.입력==4].itertuples()],c7=[[r.질문,[n2(r[3]),n2(r[4])]] for r in v19[v19.입력==7].itertuples()],
 thr=[[t,int(v13.loc[t,'고른곳']),int(v13.loc[t,'맞은곳']),n1(v13.loc[t,'정밀도']),n1(v13.loc[t,'재현율']),n2(v13.loc[t,'F1'])] for t in(50,55,60)],thrA=[[int(t)]+[int(r[k]) for k in('고른곳','맞은곳','헛걸음','놓친곳')]+[n1(r['정밀도']),n1(r['재현율']),n2(r['F1'])] for t,r in v13.iterrows()],
 one=[[n,G3('좋음','나쁨',q),G3('나쁨','좋음',q)] for n,q in(('조직 만족','Q72'),('조직 애착','Q88'),('몰입 경험','EXI'),('새 아이디어 반영','Q30'))],four=[[n]+[G3(a,c,q) for a,c in(('좋음','좋음'),('좋음','나쁨'),('나쁨','좋음'),('나쁨','나쁨'))] for n,q in(('조직 만족','Q72'),('조직 애착','Q88'),('몰입 경험','EXI'),('새 아이디어 반영','Q30'))],
 q14=[[n1(v6.loc[(2023,k),'비중_자율성안'])]+[n1(v6.loc[(2024,k),c]) for c in('비중_자율성안','승인절차좋음','Q72')] for k in B3],gr=[[n]+q3n(q,'실무자')+q3n(q,'관리자') for n,q in nm3.items()],
 wl=[[n,n1(v5.loc[(2024,'전체',k,'좋음'),'Q72']),n1(v5.loc[(2024,'전체',k,'나쁨'),'Q72'])] for n,k in(('업무량이 적당하다','좋음'),('보통','보통'),('업무량이 많다','나쁨'))],
 md=[[n,round(v10.loc[(6,k),'학습AUC'],3),round(v10.loc[(6,k),'평가AUC'],3)] for n,k in(('의사결정나무 (깊이 2)','의사결정나무 깊이 2'),('나무 (깊이 제한 없음)','의사결정나무 깊이 제한 없음'),('로지스틱 회귀','로지스틱 회귀'),('랜덤포레스트','랜덤포레스트 150그루'))],mdA=[[k,int(i),round(r['학습AUC'],3),round(r['평가AUC'],3),n1(100*r['정밀도']),n1(100*r['재현율']),n2(r['F1'])] for (i,k),r in v10.iterrows()],
 dep=[[r.level1,ko.get(r.level1) or r['이름'],n1(r.Q41),n1(r.Q72),LL[r.level1],n1(r.Q17)] for _,r in dp.iterrows()],st=[ko.get(c) or c for c in dp.level1 if c in st3],
 mae=[[n,n1(v14.loc[k,'평균오차'])] for n,k in(('평균으로만 예측','평균으로만'),('업무 결재','승인 절차'),('업무 결재, 자율성, 업무량','자율성, 승인, 업무량'),('성과 인정','성과 인정'),('성과 인정 + 업무 결재, 자율성, 업무량','성과 인정 + 자율성, 승인, 업무량'))],maeA=[[k,n1(r['평균오차']),n1(r['RMSE']),n2(r['R2'])] for k,r in v14.iterrows()],
 chg=[[n,n1(ch.Q41.iloc[i:i+10].median()),n1(ch.Q72.iloc[i:i+10].median())] for n,i in(('결재가 많이 오른 10곳',20),('중간 10곳',10),('결재가 내려간 10곳',0))])
s3['sum']=[['자율성이 높다']+[f'{v}%' for v in s3['r']['Q13']],['업무 결재가 원활하다']+[f'{v}%' for v in s3['r']['Q41']],['자율성이 높고 업무 결재가 원활한 사람의 만족']+[f"{n1(v2.loc[(y,'전체','좋음','좋음'),'Q72'])}%" for y in YY],['자율성이 높고 업무 결재가 원활하지 않은 사람의 만족']+[f"{n1(v2.loc[(y,'전체','좋음','나쁨'),'Q72'])}%" for y in YY],['조건을 모두 맞춘 차이']+[f'{s3["adj"][i][4][0]}%p' for i in(0,1)]]
print({k:v for k,v in s3.items() if k not in('dep','full','mdA')},dp.Q72.min(),dp.Q72.max(),(ch.Q41.iloc[:10]<0).sum())
print(s2['dd'],s2['rr'],s2['cf'],s2['rc'],s2['tr'])
print('Step2',{k:s2[k] for k in('q16','gap3','cross','one')},[-v.loc[('Q17',M1,y),'맞춘뒤']/-v.loc[('Q17',M1,y),'그냥'] for y in Y],{q:s2['two'][q] for q in('Q45','Q69','Q72','Q88')},s2['gapg'],s2['reg']['Q17'],sum(r[4]==3 for r in s2['dep']))
# Step 4 숫자. Step 4 장을 넣는다
import os
S4=os.environ.get('TALK_STEP','5') in('4','5');S5=os.environ.get('TALK_STEP','5')=='5'  # 기본은 Step 5까지. TALK_STEP=4면 4판
if S4:
    U4="../Step4_좋은상사/결과표/";R5=lambda o:{k:R5(v) for k,v in o.items()} if isinstance(o,dict) else [R5(v) for v in o] if isinstance(o,list) else round(o,5) if isinstance(o,float) else o
    s4={k:R5(json.load(open(U4+f'최종_{k}.json'))) for k in('표','맞춤','모델')}
    d4=pd.read_csv(U4+'6_부서123곳.csv',encoding='utf-8-sig').set_index('level1');med=d4['상사'].median();lw=d4['순위_Q72']<=31;hr=d4.loc['SZ04'];nm4=lambda c:ko.get(c) or KM.get(c) or d4.loc[c,'이름']
    d5=pd.read_csv(U4+'20_부서_네영역.csv',encoding='utf-8-sig').set_index('level1');AC=['발언권','성과인정','업무결재','경영진','신뢰','만족'];tp=d5.sort_values('믿지만둘다안됨',ascending=False).head(8)
    s4.update(med=n1(med),cor=n2(d4['상사'].corr(d4.Q72)),hit=int((lw&(d4['순위_상사']<=31)).sum()),hr=[n1(hr[k]) for k in('상사','Q72','Q17','Q41','신뢰자만족')],
     dep=[[c,nm4(c),n1(r['상사']),n1(r.Q72),(3 if r['상사']>=med else 1) if lw[c] else 0,n1(r.Q17),n1(r.Q41),n1(r['신뢰자만족'])] for c,r in d4.iterrows()],
     ar={**{c:[float(d5.loc[c,k]) for k in AC] for c in('DJBP','NV60')},'all':[s4['표']['실무자평균'][k] for k in AC]},dm=float(d5['믿지만둘다안됨'].median()),dl=[[nm4(c),float(r['믿지만둘다안됨']),float(r['하한']),float(r['상한']),c,int(r['해당']),int(r.n),float(r['상위8'])] for c,r in tp.iterrows()])
    assert sum(d[4]==3 for d in s4['dep'])==2 and lw.sum()==31 and len(d5)==123
    print('Step4',s4['ar'],s4['dl'])
# 챗봇에 쌓인 자료의 수. 장이 들어 있는 파일로 단계를 나누므로, 새 단계를 더하면 저절로 늘어난다
import glob,re
def bot():
    G='../챗봇_RAG/';V=json.load(open(G+'챗봇자료.json'));src=[('0','block0.js'),('1','talk_tpl.html'),('2','block2.js'),('3','block3.js'),('4',('block4.js','block4b.js','block4c.js')),('5','block5.js')];n={}
    from importlib.machinery import SourceFileLoader as SL
    M=SL('m','말투.py').load_module();T={}
    for k,f in src:
        for g in ([f] if isinstance(f,str) else f):
            if os.path.exists(g):
                for x in re.findall(r"[,{]t:'((?:[^'\\\\]|\\\\.)*)'",open(g).read()):T[x]=T[{**M.TITLE,**M.OLD4}.get(x,x)]=k
    RC=re.findall(r"(?:rcTitle\d+|rc64\.t)='([^']*)'",open('block4c.js').read());T.update({x:'4' for x in RC})
    for c in V['cards']:
        k='말' if c['id'][0]=='T' else T.get(c['t']);
        if not k:print('카드의 장 제목이 바뀜, 챗봇 자료를 다시 만들 것:',c['t']);continue
        n[k]=n.get(k,0)+1
    X=json.load(open(G+'시험결과.json'));L=json.load(open(G+'학습모델.json'))
    return dict(step=[[k,n[k]] for k in '012345' if k in n],word=n['말'],all=len(V['cards']),qa=len(V['qa']),gov=len(glob.glob(G+'공식자료_글/*.txt')) or 10,govc=len(V['off']['cards']),asked=X['asked'],ok=X['ok'],blind=X['blind'],ai=X.get('ai'),learn=L.get('n',0),cls=len(L['cls']),used=X.get('used'),rate=len(V['off']['rate']),sug=len(json.load(open(G+'제안질문.json'))) if os.path.exists(G+'제안질문.json') else 0)
if S5:
    S5D='../Step5_부서별제안/결과표/';x5=pd.read_csv(S5D+'7_최종_부서123곳.csv',encoding='utf-8-sig').fillna({'먼저':'','순위로 먼저':''});b5=json.load(open(S5D+'기준값.json'));K5=['소통','성과 관리','일하는 과정','리더십'];sd5=b5['sd']
    V5=['네 영역 모두 상위 25%(7곳)','재선정16','문항 12개 평균+만족 하위(25곳)','기준4']
    def both5(r):  # 먼저 볼 것: 두 방법의 답이 같고 다시 뽑아도 80% 이상 같으면 하나, 아니면 둘 이상
        if not r['먼저']:return []
        o=[r['먼저']]+[k for k in r['순위로 먼저'].split(' · ') if k!=r['먼저']];z=sorted([k for k in K5 if r[k+'_문제']],key=lambda k:-(r[k]-b5['all'][K5.index(k)])/sd5[K5.index(k)])
        if len(o)==1 and r['먼저_유지']<80 and len(z)>1:o.append(z[1])
        return [K5.index(k) for k in o]
    ag5=sorted(pd.read_csv(S5D+'6_기관_2022_2024.csv',encoding='utf-8-sig')['변화'])
    s5=dict(all=[round(v,5) for v in b5['all']],ag=ag5,xall=10.92836,xcut=round(float(x5['모름17'].nlargest(31).min()),5),dep=[[r['이름'],int(r.n),round(r['만족'],5),int(r['문제수']),[round(r[k],5) for k in K5],[int(r[k+'_문제']) for k in K5],K5.index(r['먼저']) if r['먼저'] else -1,round(r['먼저_유지'],1) if r['먼저'] else 0,r['짝'],round(r['상사신뢰'],5),round(r['짝_거리'],2),int(r['몇 기준']),[int(r[v]) for v in V5],both5(r),round(r['모름17'],5)] for _,r in x5.iterrows()])
    p5=pd.read_csv(S5D+'8_제안근거_부서123곳.csv',encoding='utf-8-sig').fillna('');g5=json.load(open(S5D+'제안기준값.json'));rr=lambda v:round(float(v),5)
    s5.update(icc=[rr(g5['icc'][k]) for k in K5+['모름']],evt=[rr(v) for v in g5['trust']],evq={k:rr(v) for k,v in g5['q'].items()},
        ev={r['이름']:[[r.get(k+'_세부',''),rr(r.get(k+'_세부유지',0)),rr(r.get(k+'_세부비율',0)),r[k+'_경력'],rr(r[k+'_경력비율']),rr(r[k+'_나머지비율']),rr(r[k+'_믿는']),r[k+'_배울곳'],rr(r[k+'_배울비율'])] for k in K5+['모름']] for _,r in p5.iterrows()})
    assert set(s5['ev'])==set(x5['이름'])
    # 세부 질문을 하나로 정한 칸은, 같은 질문으로 다시 찾은 배울 곳을 뒤에 붙인다 (10번째 곳, 11번째 비율)
    m5=pd.read_csv(S5D+'11_배울곳_세부질문.csv',encoding='utf-8-sig').fillna('').set_index('이름')
    for n,L in s5['ev'].items():
        for k,x in zip(K5,L):
            if x[1]>=80 and x[0]!={'소통':'Q25','성과 관리':'Q17','일하는 과정':'Q41'}.get(k):x+=[m5.loc[n,x[0]+'_곳'],rr(m5.loc[n,x[0]+'_비율'])]
    s5['pop']={r['이름']:round(float(r['실무자_추정'])) for _,r in pd.read_csv(S5D+'12_실무자수_추정.csv',encoding='utf-8-sig').iterrows()}
    q9=pd.read_csv(S5D+'9_세부질문_부서123곳.csv',encoding='utf-8-sig').set_index('이름');sq=json.load(open(S5D+'세부질문_흩어짐.json'));s5['how']=json.load(open(S5D+'10_계산과정.json'));s5.update(sqn=list(q9.columns),sqd=[rr(sq[c]) for c in q9.columns],sq={n:[rr(v) for v in r] for n,r in zip(q9.index,q9.values)})
BOT=bot();print('챗봇',BOT)
D=json.dumps(dict(bot=BOT,s2=s2,**({'s4':s4} if S4 else {}),**({'s5':s5} if S5 else {}),s3=s3,lis=lis,regy=regy,trend=trend,rank=rank,reg=reg,dep=dep,ov=ov,cor=cor,cnt=cnt),ensure_ascii=False,separators=(',',':'))
print(json.dumps(rank,ensure_ascii=False)); print(json.dumps(reg,ensure_ascii=False)); print(cor)
h=open('talk_tpl.html').read(); assert h.count('/*STEP0*/')==1; h=h.replace('/*STEP0*/',open('block0.js').read()); assert h.count('/*STEP2*/')==1; h=h.replace('/*STEP2*/',open('block2.js').read()); assert h.count('/*STEP3*/')==1; h=h.replace('/*STEP3*/',open('block3.js').read()); 
if S4:
    for x,y in (('const MN=MT.length','MT.push(...MT4);const MN=MT.length'),('RL.forEach(([a,b])=>{O(a).rel','RL.push(...RL4);RL.forEach(([a,b])=>{O(a).rel'),('합본 Step 0-3</p>','합본 Step 0-4</p>'),('<button data-jump="4">Step 3</button>','<button data-jump="4">Step 3</button><button data-jump="5">Step 4</button>'),('<title>합본 Step 0-3','<title>Step 0-4'),('.g9{display:grid',open('block4b.css').read()+open('block0b.css').read()+".vz .g4{fill:#77776f}.q4{display:grid;gap:12px;margin-top:20px}.q4>div{display:grid;grid-template-columns:270px 1fr 1fr;gap:12px;align-items:center}.q4 .hd{font-size:34px;font-weight:700;text-align:center}.q4 b{font-size:40px;font-weight:750;letter-spacing:-.03em;line-height:1.25}.q4 i{font-style:normal;height:178px;display:flex;flex-wrap:wrap;align-items:baseline;align-content:center;justify-content:center;font-size:108px;font-weight:850;letter-spacing:-.05em;line-height:1;font-variant-numeric:tabular-nums}.q4 i small{font-size:44px;letter-spacing:0}.q4 i em{flex-basis:100%;text-align:center;font-style:normal;font-size:28px;font-weight:600;letter-spacing:0;margin-top:10px}.q4 .k{background:#111;color:#fff}.q4 .m1{background:#dcdcd8;color:#111}.q4 .hot{background:#ff4f00;color:#111}.g9{display:grid")):
        assert h.count(x)==1,(h.count(x),x); h=h.replace(x,y)
    x='/* 본문에 나오는 장. 여기에'; assert h.count(x)==1; h=h.replace(x,open('block4.js').read().replace('만족','만\1족').replace('맞','맞\1')+x)

if S4:
    from importlib.machinery import SourceFileLoader as SL
    M=SL('m','말투.py').load_module();i=h.index('/*CHANGES*/');h=M.talk(h);D=M.talk(D)
    # 4인 통합 최종본의 장은 말투 규칙을 거치지 않고 그대로 넣는다
    assert h.count('/*STEP4B*/')==1;h=h.replace('/*STEP4B*/',open('block4b.js').read())
    for x,y in (('return k})});','return k})});\n'+open('block4c.js').read()+('/*S5B*/' if S5 else '')),("const a=tall?900:1600,b=tall?1500:900,z=Math.min(w/a,h/b);c.style.transform=`scale(${z}) translate(-50%,-50%)`;",open('block4c_fit.js').read()),('</style>\n',open('block4c.css').read()+'</style>\n'),('$(\'ev\').innerHTML=N.ev();if','$(\'ev\').innerHTML=N.ev();$(\'rel\').querySelectorAll(\'[data-page]\').forEach(b=>{if(+b.dataset.page>=rcBase)b.classList.add(\'rcLink\')});if')):
        assert h.count(x)>=1,(h.count(x),x[:60]);h=h.replace(x,y,1)
    if S5:
        for x,y in (('MT.push(...MT4);','MT.push(...MT4,...MT5);'),('RL.push(...RL4);','RL.push(...RL4,...RL5a);'),('<button data-jump="5">Step 4</button>','<button data-jump="5">Step 4</button><button data-jump="6">Step 5</button>'),('<title>Step 0-4','<title>Step 0-5')):assert h.count(x)==1,x;h=h.replace(x,y)
        _T=json.load(open('../챗봇_RAG/답변표.json',encoding='utf-8'));DPN,AGN=_T['dept'],_T['ag']
        # 123곳 표: 발표의 Step마다 확인한 것. 모두 2024년 실무자가 ‘그렇다’고 답한 비율(관리자 발언권과 차이, ‘그대로다’만 다름)
        _C=json.load(open('../챗봇_RAG/계산표.json',encoding='utf-8'));_W='../'
        _q=lambda r,q:(lambda v:None if v<0 else v/10)(r[1+2*_C['it'].index(q)]);_st=pd.read_csv(_W+'Step2_성과관리/결과표/6_부서123곳_실무자.csv',encoding='utf-8-sig').set_index('level1')['방치'];_id=pd.read_csv(_W+'Step3_일하는과정/결과표/24_부서123곳_결재와새아이디어.csv',encoding='utf-8-sig',index_col=0)['Q30']
        _b1=pd.read_csv(_W+'Step2_성과관리/결과표/1_저성과자_이후.csv',encoding='utf-8-sig').set_index(['연도','대상']).loc[(2024,'실무자'),'방치_모름제외'];_b3=pd.read_csv(_W+'Step3_일하는과정/결과표/1_비율.csv',encoding='utf-8-sig').set_index(['연도','대상','문항']).loc[(2024,'실무자','Q30'),'그렇다']
        def _row(a,b,c,stay,idea,gap=None):
            v=[_q(a,'Q50'),_q(a,'Q25'),_q(b,'Q25'),None,_q(a,'Q88'),_q(a,'Q17'),_q(a,'Q69'),_q(a,'Q45'),_q(a,'Q71'),stay,_q(a,'Q41'),_q(a,'Q13'),_q(a,'Q60'),_q(a,'Q5'),idea,_q(a,'Q52'),_q(a,'L'),_q(c,'Q72'),_q(c,'Q17'),_q(c,'Q41')]
            if v[1] is not None and v[2] is not None:v[3]=v[2]-v[1] if gap is None else gap
            return [None if x is None else round(float(x),1) for x in v]
        AG5J=json.dumps({v['n']:[AGN[v['ag']]['n'],v.get('en') or '',v.get('voicem'),v.get('voice'),_row(_C['d'][k]['SA'],_C['d'][k]['SB'],_C['cd'][k],_st[k],_id[k],v.get('gap'))] for k,v in DPN.items()},ensure_ascii=False,separators=(',',':'))
        AV5J=json.dumps([_q(_C['g']['SA'][2],'Q72')]+_row(_C['g']['SA'][2],_C['g']['SB'][2],_C['c']['Q52PSA'][2],_b1,_b3))
        i=h.index('\n',h.index('const MT4=S4.slice'));a,b=open('block5.js').read().replace('/*제안봇*/',open('block5_제안봇.js').read().replace('/*할일*/',open('block5_할일.js').read().replace('const EV5','EV5',1)).replace('/*실무*/',open('block5_실무.js').read()).replace('/*담당자*/',open('block5_담당자.js').read().replace('/*AG5*/{}',AG5J).replace('/*AW5*/[]',AV5J))).split('/*===*/');b5tail=b.strip();h=h[:i+1]+a+h[i+1:];assert h.count('/*S5B*/')==1;h=h.replace('/*S5B*/',b)
    for t,s in json.load(open('최종본_고침.json')):
        l=h.split('\n');k=[i for i,x in enumerate(l) if re.match(r"\{(?:g:\d,)?c:'[^']*',n:\d,t:'"+re.escape(t)+"'",x)];assert len(k)==1,(t,k)
        l[k[0]:k[0]+s.count('\n')+1]=s.split('\n');h='\n'.join(l)
assert h.count('/*CHANGES*/')==1; h=h.replace('/*CHANGES*/',M.hist(open('changes.js').read()+open('changes4.js').read()) +open('changes4c.js').read()+(open('changes5.js').read() if S5 else '') if S4 else open('changes.js').read()); assert h.count('/*DATA*/')==1
if S5:
    # 20분에 맞추려고 확인용 다섯 장을 부록 맨 뒤로 옮긴다. 앞 부록의 번호는 그대로 둔다
    mv=json.load(open('block5_이동.json',encoding='utf-8'));J=lambda v:json.dumps(v,ensure_ascii=False)
    for x,y in (('MT.push(...MT4,...MT5);','MT.push(...MT4,...MT5);const MV5='+J(mv['옮길 장'])+';MV5.forEach(r=>{const k=MT.indexOf(r[0]);if(k<0)throw Error(r[0]);MT.splice(k,1)});{const c=\'묻는 말에 답하는 챗봇도 만들었다\',k=MT.indexOf(c);MT.splice(k,1);MT.splice(MT.indexOf(\'챗봇과 이야기하면, 제안서가 나온다\'),0,c)}'),
        ('{const m=MT.map(O),','MV5.forEach(r=>{r[2]=O(r[0]);S.splice(S.indexOf(r[2]),1)});'+J(mv['덧붙일 말'])+".forEach(([t,a])=>{const y=O(t).say,k=y.length-1;y[k]=y[k].replace(/”$/,a+'”');if(!y[k].includes(a))throw Error(t)});{const m=MT.map(O),"),
        ('RL.push(...RL4,...RL5a);',"RL.push(...RL4,...RL5a);MV5.forEach(([t,p])=>{const i=RL.findIndex(r=>r[0]===t);if(i>=0){const a=RL.splice(i,1)[0][1],q=RL.find(r=>r[0]===p);q?q[1].push(...a.filter(x=>!q[1].includes(x))):RL.push([p,a])}});"),
        (b5tail,b5tail+"\nMV5.forEach(([t,p,x])=>{x.ap=1;S.push(x);const o=O(p);o.rel=[...(o.rel||[]),S.length-1];const l=RL.find(r=>r[0]===p);l?l[1].push(t):RL.push([p,[t]])});\n"+"O('묻는 말에 답하는 챗봇도 만들었다').g=6;\n"+open('block5_고침.js').read()+open('block5_고침2.js').read()+open('block5_고침3.js').read())):
        assert h.count(x)==1,(h.count(x),x[:60]);h=h.replace(x,y)
    a="for(const b of sg.querySelectorAll('.term'))";assert h.count(a)==1;h=h.replace(a,a.replace("'.term'","'.term:not(.hw5)'"))  # 숫자는 바로 누를 때만
    a='</style>\n';h=h.replace(a,'.term.hw5,.k .term.hw5{color:inherit;text-decoration-color:currentColor;text-decoration-thickness:.05em;text-underline-offset:.14em;letter-spacing:inherit}.term.hw5.open{color:#fff}'+a,1)
    def num(z):
        for x,y in mv['번호']:z=z.replace(x,y)
        return z
    h=num(h)
    for x,y in (("['A52','실무자 (Q52)'],['ALL52','전체 A+B (Q52)'],['ALLEEI','전체 (EEI-Sup)'],['A54','실무자 (Q54)']","['A52','실무자'],['ALL52','전체 응답자'],['ALLEEI','상사 질문 평균'],['A54','상사 업무 평가']"),):assert h.count(x)==1,x;h=h.replace(x,y)
    for x,y in (('현재 Step 4까지의 내용입니다.','Step 0부터 5까지의 내용입니다.'),('Step 4 좋은 상사의 한계','Step 4 좋은 상사의 한계 → Step 5 부서별 제안')):
        assert h.count(x)>=1,x;h=h.replace(x,y)
h=h.replace('/*DATA*/','const D='+D+';')
# 챗봇: 챗봇_RAG 폴더의 최신 자료를 발표 파일 안에 넣는다
import re
G='../챗봇_RAG/'; keep=('id','title','text','caution','source','screen','questions','keywords')
rag=[{k:v for k,v in json.loads(x).items() if k in keep} for x in open(G+'RAG_데이터.jsonl')]

if S4:
    for x in rag:x['screen']={**M.TITLE,**M.OLD4}.get(x['screen'],x['screen'])
slides=set(re.findall(r"[,{]t:'((?:[^'\\\\]|\\\\.)*)'",h))|{x.replace("\\'","'") for x in re.findall(r"[,{]t:\"([^\"]*)\"",h)}
slides|=set(re.findall(r"(?:rcTitle\d+|rc64\.t)='([^']*)'",open('block4c.js').read()));miss={d['screen'] for d in rag if d['screen'] and d['screen'] not in slides}; print('챗봇 자료',len(rag),'발표에 없는 장 제목',miss)
V=json.load(open(G+'챗봇자료.json'))
body=json.dumps(dict(cards=V['cards'],docs=V['docs'],qa=V['qa'],old=V['old'],off=V['off'],table=V['table'],raw=V['raw'],cube=V['cube'],sug=json.load(open(G+'제안질문.json')),data=rag,sense=json.load(open(G+'뜻낱말.json')),learn=json.load(open(G+'학습모델.json')),sa=json.load(open(G+'짧은답.json'))),ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
if S5:  # 초안의 챗봇 자료에서도 부록의 이름과 틀린 숫자를 같은 말로 고친다
    for x,y in json.load(open('block5_챗봇말.json',encoding='utf-8')):
        body=re.sub(x,lambda m:y,body)  # 챗봇 자료를 만들 때 이미 고친 말도 있다
js=''.join(open(G+n).read().split("if(typeof module")[0]+'\n' for n in ('검색.js','답.js','챗봇AI.js','뜻찾기.js','섞어계산.js','챗봇엔진.js','질문제안.js'))+open('chat.js').read()
for a,b in (('/*CHATCSS*/',open('chat.css').read()),('<!--CHATHTML-->',open('chat.html').read().replace('/*RAGDATA*/',body)),('/*CHATJS*/',js)): assert h.count(a)==1,a; h=h.replace(a,b)
if S5:h=num(h)
open('talk.html','w').write(h)
