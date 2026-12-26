# -*- coding: utf-8 -*-
"""직접 물어볼 질문과 정답. 숫자 정답은 챗봇 숫자표가 아니라 원자료·결과표에서 따로 계산한다. → 문답.json"""
import json,numpy as np,pandas as pd
from pathlib import Path
B=Path(__file__).resolve().parent;W=B.parent/'Step1_문제발견'/'결과표';S=Path('data/FEVS_team_v2/step0_v2')
rd=lambda p:pd.read_csv(p,encoding='utf-8-sig')
DM=['DSUPER','DAGEGRP','DFEDTEN','DSEX','DRNO','DHISP','DDIS','DMIL'];QS=['Q72','Q25','Q17','Q88','Q47','Q50','Q71','Q70','Q5','Q46','Q52','Q36','Q10']
d=pd.read_parquet(S/'fevs_2022_2024.parquet',columns=['year','POSTWT',*DM,*[q+'_pos' for q in QS]])
sh={k:pd.crosstab(d.year,d[k],normalize='index')*100 for k in DM}
gr={}
for q in QS:
    x=d[d[q+'_pos'].notna()];v=x[q+'_pos'].astype(float)*x.POSTWT
    for k in DM: gr[q,k]=100*v.groupby([x.year,x[k]]).sum()/x.POSTWT.groupby([x.year,x[k]]).sum()
IT=rd(S/'item_rates.csv');IT=IT[IT.scope=='all'].set_index(['item','year'])['weighted_pct'];G=rd(W/'1_문항별_격차_3개년.csv');G=G[G['범위']=='전체'].set_index(['문항','연도'])
R=rd(W/'3_부서별_격차와_만족_123곳.csv').set_index('부서');A=rd(W/'8_기관30곳_3개년.csv').set_index(['기관','연도']);I=rd(S/'indices.csv');I=I[I.scope=='all'].set_index(['index','year'])['weighted_pct']
f=lambda v:f'{float(v):.1f}'
s=lambda k,c,y=2024:f(sh[k].loc[y,c]);g=lambda q,k,c,y=2024:f(gr[q,k].loc[(y,c)]);a=lambda q,y=2024:f(IT[q,y]);gap=lambda q,y=2024:f(abs(G.loc[(q,y),'격차']));m=lambda q,y=2024:f(G.loc[(q,y),'관리자']);w=lambda q,y=2024:f(G.loc[(q,y),'실무자'])
dp=lambda c,k:f(R.loc[c,k]);ag=lambda c,k,y=2024:f(A.loc[(c,y),k]);ix=lambda k,y=2024:f(I[k,y]);NO='없음'
out=[]
def add(cat,t):
    for l in t.strip().split('\n'):
        q,e=l.rsplit('=>',1);e=e.strip()
        if e!=NO: e=eval("f'''"+e+"'''",globals())
        out.append(dict(c=cat,q=q.strip(),e=e))
# 정답 표기: '&' 모두 있어야 함, '~' 하나만 있으면 됨

def cx(q,k,c,p,y=2024):
    z=d[(d.year==y)&(d[k]==c)&(d.DSUPER==p)&d[q+'_pos'].notna()];return f(100*np.average(z[q+'_pos'].astype(float),weights=z.POSTWT))
add('사람 구성','''백인이 제일 많아? => {s('DRNO','B')}
흑인은 몇프로야 => {s('DRNO','A')}
2023년에 여성은 얼마나 답했어 => {s('DSEX','B',2023)}
관리자랑 실무자 비율 => {s('DSUPER','A')}&{s('DSUPER','B')}
군대 다녀온 사람은 몇 퍼센트야 => {s('DMIL','A')}
40살 넘은 사람 비율 => {s('DAGEGRP','B')}
10년 미만 근무자는 얼마나 돼 => {s('DFEDTEN','A')}
히스패닉은 몇 % => {s('DHISP','A')}''')
add('질문별 결과','''급여 만족하는 사람이 몇 프로야 => {a('Q71')}
2023년 발언권은 몇 %였어 => {a('Q25',2023)}
상사가 말을 잘 들어준대? => {a('Q50')}
직무 만족은 몇 퍼센트야 => {a('Q70')}
업무량이 적당하다고 한 사람 => {a('Q5')}
성과 인정에서 관리자는 몇 % => {m('Q17')}
회사를 추천한다는 사람은 얼마나 => {a('Q46')}
경영진을 존경한다는 비율은 => {a('Q62')}
설문이 쓰일 거라고 믿는 실무자는 => {w('Q47')}
애착은 관리자가 더 높지 => {m('Q88')}&{w('Q88')}''')
add('집단 비교','''흑인 만족도 => {g('Q72','DRNO','A')}
아시아계는 만족해? => {g('Q72','DRNO','C')}
남자 만족도는 몇 프로 => {g('Q72','DSEX','A')}
40세 미만 발언권 => {g('Q25','DAGEGRP','A')}
장애인 만족도 2022년 => {g('Q72','DDIS','A',2022)}
남녀 발언권 차이 있어? => {g('Q25','DSEX','A')}&{g('Q25','DSEX','B')}''')
add('부서와 기관','''FBI 만족도 => {dp('DJFB','Q72')}
연방교정국은 왜 유명해 => 30.2~없음
국세청 차이는 몇 %p야 => {dp('TR93','격차')}
재무부 만족도 알려줘 => {ag('TR','만족')}
산림청 발언권은 => {dp('AG05','Q25_실무자')}''')
add('순위','''만족 꼴등 부서 => 연방교정국
만족 1등 부서 => {f(R.Q72.max())}
차이가 제일 큰 질문 => Q25
발언권이 제일 낮은 부서 => {f(R['Q25_실무자'].min())}
차이 큰 부서 5곳 => {f(R['격차'].nlargest(5).iloc[-1])}''')
add('데이터 준비','''데이터 몇 건이야 => 1,857,553
왜 547,745건이야 => 직급
459,677건은 뭐야 => 인적사항
부서가 몇 개야 => 163~123
가중치가 뭐야 => 구성
X는 뭐야 => 모름~모르~해당
왜 미국 데이터 썼어 => 공개
이직 데이터는 왜 없어 => 이직~퇴사~없음''')
add('문제 발견','''차이가 크면 만족이 낮아? => −0.25~16곳~자금지원실
그래서 뭐가 문제야 => 15.4~16곳~갈리~실무자
차이가 3년 동안 줄었어? => 19.4&15.4
조건 맞추면 차이가 얼마야 => 14.6
상사 탓은 아니라는 거지 => 83.0''')
add('코치 질문','''그래서 어쩌라는 거야 => 실무자
이걸 어디에 써먹어 => 부서~실무자
비전공자도 이해할 수 있게 한 줄로 => 실무자~16곳
제일 중요한 숫자는 => 15.4~16곳
놓친 16곳은 어디야 => 연방교정국~없음~16곳''')
add('강사 질문','''효과크기가 얼마예요 => 0.36
상관계수는 몇이에요 => −0.25~0.84
신뢰구간은요 => 95%~오차~13.4
회귀모형 식이 뭐예요 => %p~직급
부서 선정 기준이 뭔가요 => 300명
원인이라고 할 수 있어요? => 원인을 증명~원인과 결과''')
add('자료에 없는 질문','''오늘 점심 뭐 먹지 => 없음
연봉 얼마야 => 없음
학력별 만족도 => 없음
2025년 만족도는 => 없음
한국 공무원 만족도는 => 없음''')
(B/'문답_새질문4.json').write_text(json.dumps(out,ensure_ascii=False,indent=0));print('새 질문4',len(out))
