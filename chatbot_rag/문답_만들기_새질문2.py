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
add('사람 구성','''동양계 직원은 비중이 어느 정도죠 => {s('DRNO','C')}
백인 비중은 해마다 비슷한가요 => {s('DRNO','B',2022)}&{s('DRNO','B')}
설문에 여성이 더 적극적으로 답했나요 => {s('DSEX','B')}~42%
관리자 응답이 너무 적은 거 아니에요? => {s('DSUPER','B')}
나이 많은 사람 위주로 답한 건 아닌가요 => {s('DAGEGRP','B')}
근속 20년 초과 직원 비율은 줄었나요 => {s('DFEDTEN','C',2022)}&{s('DFEDTEN','C')}
성별을 밝히지 않은 답은 얼마나 되나요 => 22.0''')
add('질문별 결과','''직원들이 상사를 신뢰하는 편인가요 => {a('Q52')}
발언권이 가장 낮았던 해는 언제인가요 => {a('Q25',2022)}
성과 인정이 절반도 안 되나요 => {a('Q17')}
경영진에 대한 신뢰는 상사보다 낮은가요 => {ix('EEI_Lead')}~{a('Q62')}
만족도가 60%를 넘나요 => {a('Q72')}
Q5 점수가 관리자에게 더 낮은 게 맞나요 => {m('Q5')}&{w('Q5')}
설문 결과를 회사가 활용할 거라고 기대하나요 => {a('Q47')}~{w('Q47')}
급여와 직무 중 무엇에 더 만족하나요 => {a('Q71')}&{a('Q70')}
상사 존중과 상사 경청 중 뭐가 높아요 => {a('Q51')}&{a('Q50')}
직원들은 신고해도 보복이 없다고 믿나요 => {a('Q8')}''')
add('집단 비교','''여성 직원이 발언권을 덜 느끼는 이유는 => {g('Q25','DSEX','B')}&알 수 없
젊은 층은 애착이 약한가요 => {g('Q88','DAGEGRP','A')}
오래 다닐수록 발언권이 커지나요 => {g('Q25','DFEDTEN','A')}&{g('Q25','DFEDTEN','C')}
장애가 있는 직원과 없는 직원의 만족 차이는 => {g('Q72','DDIS','A')}&{g('Q72','DDIS','B')}
아시아계 직원의 발언권은 어떤가요 => {g('Q25','DRNO','C')}''')
add('부서와 기관','''국세청이랑 연방교정국 어디가 더 불만이야 => {dp('TR93','Q72')}&{dp('DJBP','Q72')}
국립보건원의 설문 신뢰는 어느 정도예요 => {dp('HE09','Q47')}
내가 아는 FBI는 만족도가 높을 것 같은데 => {dp('DJFB','Q72')}
사회보장청 만족도는 나아지고 있나요 => {ag('SZ','만족',2022)}&{ag('SZ','만족')}
해군에서 가장 만족이 낮은 부서는 => 함대전력사령부
법무부 안에서 만족이 가장 낮은 곳은 => 연방교정국''')
add('순위','''만족도가 제일 많이 오른 기관은 => %
성과 인정이 높은 부서 세 곳만 알려줘 => {f(R.Q17.nlargest(3).iloc[-1])}
애착이 제일 약한 부서는 어디예요 => {f(R.Q88.min())}
관리자와 실무자가 거의 똑같이 답한 문항은 => Q23~0.6''')
add('코치 질문','''이 분석을 왜 우리가 알아야 하죠 => 평균~실무자~부서
현업에 돌아가면 제일 먼저 무엇을 확인해야 합니까 => 실무자
만족도가 올랐다면 문제가 없는 것 아닌가요 => 갈리~갈립~평균
차이가 줄고 있으니 그냥 둬도 되지 않을까요 => 15.4
관리자에게 책임을 묻자는 건가요 => 아닙니다
발표의 근거가 되는 숫자 세 개만 말해보세요 => 15.4~16곳
실무자와 관리자 중 누구 말을 믿어야 하나요 => 실무자
우리 팀에도 똑같이 설문을 해볼 수 있을까요 => 다른 조직~그대로
성과 인정은 왜 중요하다고 보나요 => 0.84
결론이 너무 당연하게 들리는데요 => 놓치는지~실제 권한''')
add('강사 질문','''종속변수와 독립변수는 무엇인가요 => Q25~발언권~직급
기관별 차이는 통제했나요 => 소속
가중치를 회귀에도 적용했나요 => 가중
결측을 미상으로 넣으면 결과가 달라집니까 => 14.6
응답자가 늘어난 게 결과에 영향을 주지 않았나요 => 30개 기관~구성
순위 상관은 봤나요 => 없음~−0.25
유의하지 않은 결과도 있었나요 => Q88~없음~애착
복수응답 문항은 어떻게 처리했나요 => 여러 개~복수~Q16
원자료는 어디서 받을 수 있나요 => OPM
상관이 음수라는 건 무슨 뜻이죠 => −0.25~약
신뢰구간에 0이 들어가면 무슨 뜻인가요 => 0
문항 71개를 다 비교하면 우연히 큰 게 나오지 않나요 => 3년''')
add('자료에 없는 질문','''직원 자살률 => 없음
회사 매출은 얼마야 => 없음
연차 며칠 쓸 수 있어 => 없음
팀장 욕해도 돼? => 없음
비밀번호 알려줘 => 없음
너는 사람이야 => 분석한 결과를 알려
서울 맛집 => 없음
부서원 전화번호 => 없음''')
(B/'문답_새질문2.json').write_text(json.dumps(out,ensure_ascii=False,indent=0));print('새 질문',len(out))
