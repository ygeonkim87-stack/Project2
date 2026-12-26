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
add('사람 구성','''답한 사람 중에 흑인이 차지하는 비율 좀 => {s('DRNO','A')}
여성 비율이 가장 높았던 해는 => {s('DSEX','B')}
2023년 40세 이상은 몇 프로였나 => {s('DAGEGRP','B',2023)}
실무자가 관리자보다 몇 배나 많아 => {s('DSUPER','A')}
참전 경험자는 얼마나 되나 => {s('DMIL','A')}
근속별 응답 비중 보여줘 => {s('DFEDTEN','A')}&{s('DFEDTEN','B')}
여성 중 흑인 비율은 => 없음~{s('DRNO','A')}''')
add('질문별 결과','''직원들은 자기 급여를 어떻게 생각해 => {a('Q71')}
발언권 점수가 2022년보다 얼마나 올랐지 => {a('Q25',2022)}&{a('Q25')}
성과 인정이 낮은 편이야? => {a('Q17')}
우리 부서 목표를 안다고 한 사람은 => {a('Q26')}
부서끼리 소통이 잘 된다고 해? => {a('Q60')}
상사 조언이 도움 된다는 비율 => {a('Q55')}
조직이 사명을 잘 수행한다는 답 => {a('Q37')}
2023년 상사 경청 격차 => {gap('Q50',2023)}
상사 신뢰와 경영진 존경을 비교하면 => {a('Q52')}&{a('Q62')}
애착에 부정적으로 답한 사람은 => 1~2점
재택을 전혀 안 하는 사람은 => 26.7
Q36 3년 추이 => {a('Q36',2022)}&{a('Q36')}''')
add('집단 비교','''남녀 급여 만족은 어떻게 달라 => {g('Q71','DSEX','A')}&{g('Q71','DSEX','B')}
히스패닉 직원의 발언권 => {g('Q25','DHISP','A')}
젊은 직원일수록 업무량이 많다고 느껴? => {g('Q5','DAGEGRP','A')}&{g('Q5','DAGEGRP','B')}
백인 관리자의 만족도 => {cx('Q72','DRNO','B','B')}
근속이 길면 애착도 높아? => {g('Q88','DFEDTEN','A')}&{g('Q88','DFEDTEN','C')}~{g('Q88','DFEDTEN','C')}
2022년 흑인 발언권은 => {g('Q25','DRNO','A',2022)}
여성 실무자의 상사 경청 => {cx('Q50','DSEX','B','A')}''')
add('부서와 기관','''국방부 교육활동기관 만족은 => {dp('DD16','Q72')}
이민심사국 발언권 차이 알려줘 => {dp('DJIR','격차')}
국토안보부에서 가장 만족이 높은 부서 => {f(R[R['기관']=='HS'].Q72.max())}
통계국 중에 노동통계국은 만족도가 어때 => {dp('DL03','Q72')}
에너지부 만족도 2023년 => {ag('DN','만족',2023)}
비밀경호국이랑 마약단속국 비교 => {dp('HS12','Q72')}&{dp('DJEA','Q72')}''')
add('순위','''차이가 작은 부서 3곳 => {f(R['격차'].nsmallest(3).iloc[-1])}
설문을 가장 안 믿는 부서는 => {f(R.Q47.min())}
제일 많이 떨어진 질문은 => Q
가장 만족도가 낮은 기관 세 곳 => {f(A.xs(2024,level='연도')['만족'].nsmallest(3).iloc[-1])}''')
add('데이터 준비','''가중치가 없으면 결과가 왜곡되나요 => 구성~66.0
질문이 바뀐 연도는 언제야 => 2023년
답변이 가장 많은 해는 => 674,207
부서 이름을 어떻게 한국어로 바꿨어 => 없음~한국어
4점도 긍정으로 치나요 => 4~5점~4점이나 5점
빈칸을 그대로 둔 이유 => 58.9~빈칸
코드북은 있어? => 전처리 자료''')
add('문제 발견','''만족도는 올랐는데 뭐가 문제라는 거야 => 갈리~갈립~83.0
차이가 큰 부서와 불만 부서가 얼마나 겹쳐 => 15곳
차이가 제일 큰 부서도 만족이 낮아? => 심리운영
실무자 만족이 낮은데 차이가 작은 사례는 => 함대전력사령부
경청 차이는 왜 작아 => 83.0~2.7''')
add('코치 질문','''인사 담당자가 이 결과로 할 수 있는 첫 번째 행동은 => 실무자
한마디로 설득해 보세요 => 실무자~16곳
반대 의견이 나오면 어떻게 답할 건가요 => 권한
발표에서 가장 자신 있는 부분은 => 3년 모두
다른 회사도 이런 문제가 있을까요 => 그대로 적용~없음~미국~다른''')
add('강사 질문','''95퍼센트 신뢰구간을 설명해 주세요 => 오차
회귀계수는 어떻게 해석하나요 => %p
왜 부서 단위 상관을 봤나요 => 부서
집단 간 표본 크기 차이는 문제 없나요 => 없음~가중치~300명
결측 비율이 가장 높은 항목은 뭔가요 => 22.0
응답률이 해마다 다른데 비교해도 되나요 => 구성~전체 답의 변화~가중치
가설검정은 했나요 => 신뢰구간~15곳~95%''')
add('자료에 없는 질문','''부산 날씨 => 없음
상사 연락처 알려줘 => 없음
이혼한 직원 비율 => 없음
올해 성과급 얼마 나와 => 없음
노래 불러줘 => 없음''')
(B/'문답_새질문3.json').write_text(json.dumps(out,ensure_ascii=False,indent=0));print('새 질문3',len(out))
