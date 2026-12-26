# -*- coding: utf-8 -*-
"""원고/*.md + 분석 결과표 → 챗봇 자료(RAG_데이터.jsonl, RAG_데이터.csv). 숫자가 결과표와 다르면 멈춘다."""
import re,json,csv,sys,datetime,pandas as pd
from pathlib import Path
B=Path(__file__).resolve().parent;P=B.parent;W=P/'Step1_문제발견'/'결과표';S=Path('data/FEVS_team_v2/step0_v2')
rd=lambda p:pd.read_csv(p,encoding='utf-8-sig')
T=rd(W/'1_문항별_격차_3개년.csv');T=T[T['범위']=='전체'];R=rd(W/'3_부서별_격차와_만족_123곳.csv');V=rd(W/'7_합본_회귀_부서123곳.csv');X=rd(S/'crosswalk.csv').set_index('통합 변수');I=rd(S/'indices.csv');I=I[I.scope=='all'];IT=rd(S/'item_rates.csv');IT=IT[IT.scope=='all'].set_index(['item','year']);A3=rd(W/'8_기관30곳_3개년.csv')
KN=pd.read_csv(B/'부서_한글이름.csv',dtype=str).fillna('').set_index('코드')
AG={'AF':'공군부','AG':'농무부','AM':'국제개발처(USAID)','AR':'육군부','CM':'상무부','CU':'신용조합감독청','DD':'국방부 직할기관','DJ':'법무부','DL':'노동부','DN':'에너지부','DR':'연방에너지규제위원회','ED':'교육부','EE':'고용기회평등위원회(EEOC)','EP':'환경보호청(EPA)','FT':'연방거래위원회(FTC)','GS':'조달청(GSA)','HE':'보건복지부','HS':'국토안보부','HU':'주택도시개발부','IN':'내무부','NF':'국립과학재단','NQ':'국립문서기록청','NU':'원자력규제위원회','NV':'해군부','OM':'인사관리처(OPM)','SB':'중소기업청','ST':'국무부','SZ':'사회보장청','TD':'교통부','TR':'재무부'}
f=lambda x:f'{float(x):.1f}'; O=lambda n:'가장' if int(n)==1 else f'{int(n)}번째로'; Y=(2022,2023,2024); D=[]
def add(id,title,text,cat,step,years,src,q,kw,screen='',caution=''):
    D.append(dict(id=id,title=title,text=text.strip(),category=cat,step=step,years=years,source=src,screen=screen,caution=caution,questions=q,keywords=kw,updated=''))
R['c']=R['부서'].map(KN['한글이름']);assert R.c.notna().all() and R.c.is_unique
g31=set(R.nlargest(31,'격차')['부서']);s31=set(R.nsmallest(31,'Q72')['부서'])
ls=lambda d,k:', '.join(f"{r.c} {f(r[k])}%" for _,r in d.iterrows())
lo=R[R['부서'].isin(s31)].sort_values('Q72')
VAR={'부서31':f"실무자 만족이 낮은 순서로 적었다. 발언권 차이가 큰 31곳에도 든 15곳: {ls(lo[lo['부서'].isin(g31)],'Q72')}.\n차이로는 놓친 16곳: {ls(lo[~lo['부서'].isin(g31)],'Q72')}.\n가장 낮은 곳은 {lo.iloc[0].c}({f(lo.iloc[0].Q72)}%)이다.",
 '격차상위':'발언권 차이(Q25)가 큰 10곳: '+', '.join(f"{r.c} {f(r['격차'])}%p" for _,r in R.nlargest(10,'격차').iterrows())+'.\n가장 작은 5곳: '+', '.join(f"{r.c} {f(r['격차'])}%p" for _,r in R.nsmallest(5,'격차').iterrows())+'.'}
# 1) 사람이 쓴 원고
for p in sorted((B/'원고').glob('*.md')):
    for m in re.finditer(r'^## \[([A-Z0-9]+-\d+)\] (.+?)\n(.*?)(?=^## |\Z)',p.read_text(),re.M|re.S):
        id,t,b=m.groups();meta=dict(re.findall(r'^- (단계|종류|연도|출처|화면|질문|검색어): (.+)$',b,re.M));body=re.sub(r'^- (단계|종류|연도|출처|화면|질문|검색어): .+\n?','',b,flags=re.M).strip()
        assert meta.get('출처') and meta.get('질문') and meta.get('검색어'),id
        body=re.sub(r'\{\{(.+?)\}\}',lambda k:VAR[k[1]],body);c=''
        if '\n주의: ' in body: body,c=body.split('\n주의: ',1)
        add(id,t.strip(),body,meta.get('종류','결과' if id[0]=='S' and id[1]=='1' else '설명'),meta.get('단계','공통'),[int(y) for y in re.findall(r'\d{4}',meta.get('연도',''))],meta['출처'],[q.strip() for q in meta['질문'].split(' / ')],[k.strip() for k in meta['검색어'].split(',')],meta.get('화면',''),c.strip())
hand=len(D)
# 2) 질문별
reg={(r['문항'],r['연도']):r for _,r in V[V['대상']=='모두 답한 사람'].iterrows()}
for q,g in T.groupby('문항',sort=False):
    g=g.set_index('연도');ys=[y for y in Y if y in g.index];x=X.loc[q];n5=71 if len(ys)==3 else 0
    s=f"질문: {x['한글 요약']}. 번호는 2023~2024년 {q}, "+(f"2022년 {x['2022 원본']}이다." if len(ys)==3 else '2022년에는 묻지 않았다.')
    s+='\n'+' '.join(f"{y}년 긍정 비율은 전체 {f(IT.loc[(q,y),'weighted_pct'])}%, 실무자 {f(g.loc[y,'실무자'])}%, 관리자 {f(g.loc[y,'관리자'])}%로 차이는 {f(g.loc[y,'격차'])}%p다." for y in ys)
    r24=int((T[T['연도']==2024]['격차']>g.loc[2024,'격차']).sum()+1);s+=f"\n2024년 76개 문항 중 차이가 {'가장' if r24==1 else str(r24)+'번째로'} 크다. 오즈비는 {g.loc[2024,'오즈비']:.2f}다."
    if (q,2024) in reg: s+=' 비슷한 사람끼리 비교하면(회귀분석) '+', '.join(f"{y}년 {f(reg[q,y]['맞춘뒤'])}%p" for y in Y)+'다.'
    add('Q-'+q,f"{q} {x['한글 요약']}",s,'질문별 결과','Step 1',ys,'결과표 1_문항별_격차_3개년, 전처리 item_rates',[f'{q} 결과 알려 줘',f"{x['한글 요약']}에 몇 %가 그렇다고 했어?"],[q,'긍정 비율','문항','질문'],'', '차이가 음수면 관리자가 더 낮다.' if g['격차'].min()<0 else '')
s='성과가 낮은 동료가 부서에서 보통 어떻게 되는지 고르는 질문이다. 여러 개를 고를 수 있어 합이 100%를 넘는다. 모름을 포함한 전체 중 비율이다.\n'
for k in range(1,7): s+=f"{X.loc[f'Q16_{k}','한글 요약']}(Q16_{k}): "+', '.join(f"{y}년 {f(IT.loc[(f'Q16_{k}',y),'weighted_pct'])}%" for y in Y)+'. '
add('Q-Q16','Q16 성과가 낮은 동료는 어떻게 되나',s,'질문별 결과','Step 0',list(Y),'전처리 item_rates',['저성과자는 어떻게 돼?','성과가 낮은 동료가 그대로 남아 있어?','Q16 결과 알려 줘'],['저성과자','성과가 낮은','방치','Q16','해임'],'‘모름’은 ‘아니오’가 아니다','모름을 빼면 저성과가 계속된다(Q16_2)는 2024년 50.4%다. 2022년은 복수 선택 안내 문구가 조금 달랐다.')
w=rd(S/'q91.csv').dropna(subset=['category']);lab={1:'자주 재택하거나 원격근무 계약이 있음',2:'가끔 재택(필요할 때부터 주 2일까지)',3:'재택하지 않음(현장 근무 필요, 기술 문제, 승인 못 받음)',4:'스스로 재택하지 않기로 함'}
s='답한 사람 중 가중치를 적용한 비율이다.\n'+' '.join(f"{y}년: "+', '.join(f"{lab[int(r.category)]} {f(100*r.w/w[w.year==y].w.sum())}%" for r in w[w.year==y].itertuples())+'.' for y in Y)
add('Q-Q91','Q91 재택근무를 얼마나 하나',s,'질문별 결과','Step 0',list(Y),'전처리 q91',['재택근무 비율은?','원격근무를 얼마나 해?'],['재택근무','원격근무','텔레워크','Q91'],'','2022년은 질문 문구와 세부 보기가 달라 공개된 네 묶음으로만 비교한다. 재택과 만족의 관계는 아직 분석하지 않았다.')
# 3) 공식 지수
nm={'GSI':('전반적 만족','조직 추천(Q46), 직무(Q70), 급여(Q71), 조직(Q72) 만족'),'EXI':('몰입 경험','영감, 성취감, 애착, 사명 공감, 공익 기여(Q86~Q90)'),'EEI':('몰입 환경','경영진, 직속 상사, 직무 경험 세 하위 지수의 평균'),'EEI_Sup':('직속 상사 지수','직원 개발 지원, 경청, 존중, 신뢰, 상사 평가(Q48, Q50, Q51, Q52, Q54)'),'EEI_Lead':('경영진 지수','Q57, Q58, Q59, Q61, Q62'),'EEI_Intr':('직무 경험 지수','Q2, Q3, Q4, Q6, Q7'),'PCI':('업무 성과 자신감','Q20, Q21, Q22, Q23')}
piv=I.pivot(index='index',columns='year',values='weighted_pct')
for k,(n,c) in nm.items(): add('G-'+k,f'{n}({k})',f"{n}({k})은 {', '.join(f'{y}년 {f(piv.loc[k,y])}%' for y in Y)}다. 3년 동안 {f(piv.loc[k,2024]-piv.loc[k,2022])}%p 올랐다.\n구성 문항은 {c}이며, 문항별 긍정 비율의 평균으로 계산한다.",'공식 지수','Step 1',list(Y),'OPM 지수 산식, 전처리 indices',[f'{n} 점수는?',f'{k}가 뭐야?'],[k,n,'지수'],'평균은 2년 연속 올랐다')
# 4) 부서
R['Q17r']=R['Q17'].rank(ascending=False).astype(int)
for _,r in R.iterrows():
    k=r['부서'];b=(k in g31)+2*(k in s31);o=KN.loc[k,'다른이름']
    s=f"{r.c}의 영문 이름은 {r['이름']}, 코드는 {k}이고 {AG[r['기관']]} 소속이다. 2024년 실무자 {int(r['n_실무자']):,}명, 관리자 {int(r['n_관리자']):,}명이 답했다.\n실무자 만족(Q72)은 {f(r.Q72)}%로 123곳 중 {O(r['만족낮은순위'])} 낮다. 발언권(Q25)은 실무자 {f(r['Q25_실무자'])}%, 관리자 {f(r['Q25_관리자'])}%로 차이는 {f(r['격차'])}%p(95% 신뢰구간 ±{f(1.96*r['격차_SE'])}%p)이고 123곳 중 {O(r['격차순위'])} 크다.\n실무자의 성과 인정(Q17)은 {f(r.Q17)}%, 애착(Q88)은 {f(r.Q88)}%, 설문 신뢰(Q47)는 {f(r.Q47)}%다.\n"
    s+=['만족이 낮은 31곳과 차이가 큰 31곳에 모두 들지 않는다.','차이가 큰 31곳에는 들지만 만족이 낮은 31곳에는 들지 않는다.','만족이 낮은 31곳인데 차이가 큰 31곳에는 들지 않아, 차이만 보면 놓치는 부서다.','만족이 낮은 31곳이면서 차이가 큰 31곳에도 든다.'][b]
    add('D-'+k,f'{r.c} 2024년 결과',s,'부서별 결과','Step 1',[2024],'결과표 3_부서별_격차와_만족_123곳',[f'{r.c}는 어때?',f'{r.c} 만족도 알려 줘'],[k,r['이름'],AG[r['기관']]]+o.split(),'절반을 놓친다','부서 이름은 한국어로 옮긴 것이다. 작은 순위 차이는 오차 범위 안일 수 있다.')
# 5) 사람 구성별
TB=json.loads((B/'답변표.json').read_text());IL={'Q72':'조직 만족','Q25':'발언권','Q17':'성과 인정','Q88':'조직 애착','Q47':'설문 신뢰','Q50':'상사의 경청','Q71':'급여 만족'}
for k,e in TB['demo'].items():
    vs=list(e['v'].items());s='답한 사람 구성(가중치 적용 전): '+' '.join(f"{y}년 "+', '.join(f"{n} {f(e['s'][c][i])}%" for c,n in vs)+'.' for i,y in enumerate(Y))
    s+='\n2024년 긍정 비율(가중치 적용): '+' '.join(f"{l}({q})은 "+', '.join(f"{n} {f(TB['item'][q]['g'][k+c][2])}%" for c,n in vs)+'.' for q,l in IL.items())
    s+=f"\n이 정보가 빈칸인 답은 2022년 {f(e['b'][0])}%, 2023년 {f(e['b'][1])}%, 2024년 {f(e['b'][2])}%다."
    add('N-'+k,f"{e['n']}별 구성과 주요 결과",s,'사람별 결과','Step 0',list(Y),'FEVS 2022~2024년 공개 데이터 집계',[f"{e['n']} 비율은?",f"{e['n']}별 만족은?",f"{e['n']}에 따라 답이 달라?"],[e['n'],k,'비율','구성',*e['v'].values()],'누가 답했나' if k in ('DSUPER','DSEX','DAGEGRP','DFEDTEN') else '','집단 사이의 차이는 관련성이며 원인이 아니다. 해당 정보를 답한 사람만 계산했다.')
# 6) 기관
for k,g in A3.groupby('기관'):
    g=g.set_index('연도');assert (g['n_실무자']>=300).all() and (g['n_관리자']>=80).all(),k
    s=f"{AG[k]}의 영문 이름은 {g['이름'].iloc[0]}, 코드는 {k}다.\n"+' '.join(f"{y}년 실무자 만족(Q72) {f(g.loc[y,'만족'])}%(30곳 중 {O(g.loc[y,'만족낮은순위'])} 낮음), 발언권 차이(Q25) {f(g.loc[y,'격차'])}%p({O(g.loc[y,'격차순위'])} 큼)." for y in Y)
    dd=R[R['기관']==k];s+='\n2024년 부서별 결과가 있는 곳: '+', '.join(dd.c)+'.' if len(dd) else ''
    add('A-'+k,f'{AG[k]} 3년 결과',s,'기관별 결과','Step 1',list(Y),'결과표 8_기관30곳_3개년',[f'{AG[k]}는 어때?',f'{AG[k]} 3년 추이 알려 줘'],[k,g['이름'].iloc[0],'기관'],'3년을 봐도 대부분 놓친다','3년 모두 이름이 공개된 30곳 안에서의 순위다.')
# 검사
assert len({d['id'] for d in D})==len(D)
al=(P/'발표'/'프로젝트2_합본_Step0-1.md').read_text()+' '+' '.join(d['text'] for d in D[hand:])+' '.join(VAR.values())
bad=[(d['id'],n) for d in D[:hand] for n in re.findall(r'\d[\d,]*\.\d+|\d{1,3}(?:,\d{3})+',d['text']+d['caution']) if n not in al]
names=[d['id'] for d in D if re.search(r'팀원',json.dumps(d,ensure_ascii=False))]
if bad or names: print('확인 필요: 근거 문서에 없는 숫자',bad,'이름',names);sys.exit(1)
# 바뀐 자료만 날짜를 새로 적는다
out=B/'RAG_데이터.jsonl';old={}
if out.exists(): old={d['id']:d for d in map(json.loads,out.read_text().splitlines())}
today=datetime.date.today().isoformat();new=ch=0
for d in D:
    o=old.get(d['id']);same=o and {k:v for k,v in o.items() if k!='updated'}=={k:v for k,v in d.items() if k!='updated'};d['updated']=o['updated'] if same else today;new+=o is None;ch+=bool(o and not same)
gone=set(old)-{d['id'] for d in D}
out.write_text('\n'.join(json.dumps(d,ensure_ascii=False) for d in D)+'\n')
with open(B/'RAG_데이터.csv','w',encoding='utf-8-sig',newline='') as h:
    w=csv.writer(h);w.writerow(['번호','제목','내용','주의','종류','단계','연도','출처','발표 화면','예상 질문','검색어','바뀐 날'])
    for d in D:w.writerow([d['id'],d['title'],d['text'],d['caution'],d['category'],d['step'],' '.join(map(str,d['years'])),d['source'],d['screen'],' / '.join(d['questions']),', '.join(d['keywords']),d['updated']])
print('자료',len(D),pd.Series([d['category'] for d in D]).value_counts().to_dict(),'| 새로',new,'바뀜',ch,'빠짐',sorted(gone),'| 가장 긴 글자수',max(len(d['text']) for d in D))
if new or ch or gone:
    with open(B/'변경기록.md','a') as h:h.write(f'- {today}: 전체 {len(D)}개 (새로 {new}, 바뀜 {ch}, 빠짐 {len(gone)})\n')
