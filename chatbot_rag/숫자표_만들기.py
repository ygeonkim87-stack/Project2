# -*- coding: utf-8 -*-
"""챗봇이 바로 답할 숫자표(답변표.json)를 분석 파일에서 만든다. 결과표와 다르면 멈춘다."""
import json,numpy as np,pandas as pd
from pathlib import Path
B=Path(__file__).resolve().parent;W=B.parent/'Step1_문제발견'/'결과표';S=Path('data/FEVS_team_v2/step0_v2');Y=[2022,2023,2024]
src=(B/'만들기.py').read_text();AG=eval(src[src.index('AG={')+3:src.index('}',src.index('AG={'))+1])
X=pd.read_csv(S/'crosswalk.csv').set_index('통합 변수')
DEMO={'DSUPER':('직급',{'A':'실무자','B':'관리자'}),'DAGEGRP':('나이',{'A':'40세 미만','B':'40세 이상'}),'DFEDTEN':('근속',{'A':'10년 이하','B':'11~20년','C':'20년 초과'}),'DSEX':('성별',{'A':'남성','B':'여성'}),'DRNO':('인종',{'B':'백인','A':'흑인','C':'아시아계','D':'그 밖의 집단'}),'DHISP':('히스패닉 여부',{'A':'히스패닉','B':'히스패닉 아님'}),'DDIS':('장애 여부',{'A':'장애 있음','B':'장애 없음'}),'DMIL':('군 복무',{'A':'군 복무 경험 있음','B':'군 복무 경험 없음'})}
items=[f'Q{i}' for i in list(range(1,16))+list(range(17,73))+list(range(86,91))]
d=pd.read_parquet(S/'fevs_2022_2024.parquet',columns=['year','POSTWT',*DEMO,*items]);w=d.POSTWT.to_numpy(float);yr=d.year.to_numpy()
r1=lambda x:None if x is None or not np.isfinite(x) else round(float(x)+1e-9,1)
out={'years':Y,'demo':{},'item':{}}
masks={}
for k,(n,v) in DEMO.items():
    a=d[k].astype(object).to_numpy();e={'n':n,'v':v,'s':{},'w':{},'b':[r1(100*pd.isna(a[yr==y]).mean()) for y in Y]}
    ok=~pd.isna(a)
    for c in v:
        m=a==c;masks[k,c]=m;e['s'][c]=[r1(100*(m&(yr==y)).sum()/(ok&(yr==y)).sum()) for y in Y];e['w'][c]=[r1(100*w[m&(yr==y)].sum()/w[ok&(yr==y)].sum()) for y in Y]
        e.setdefault('c',{})[c]=[int((m&(yr==y)).sum()) for y in Y]
    out['demo'][k]=e
ym={y:yr==y for y in Y}
for q in items:
    v=pd.to_numeric(d[q],errors='coerce').to_numpy(float);ok=v>=1;ok&=v<=5;e={'t':X.loc[q,'한글 요약']}
    def rate(m,f):
        r=[]
        for y in Y:
            k=m&ok&ym[y];s=w[k].sum();r.append(r1(100*w[k&f].sum()/s) if s>0 else None)
        return r
    T=np.ones(len(v),bool);pos=v>=4
    e['a']=rate(T,pos);e['mid']=rate(T,v==3);e['neg']=rate(T,v<=2);e['g']={k+c:rate(m,pos) for (k,c),m in masks.items()}
    out['item'][q]=e
# 직급과 다른 인적사항을 함께 본 값 (주요 질문 10개)과 구성
KEY=['Q72','Q25','Q17','Q88','Q47','Q50','Q71','Q70','Q5','Q46'];out['x']={};out['xs']={}
for q in KEY:
    v=pd.to_numeric(d[q],errors='coerce').to_numpy(float);ok=(v>=1)&(v<=5);pos=v>=4
    for (k,c),m in masks.items():
        if k=='DSUPER': continue
        for p in 'AB':
            z=m&masks['DSUPER',p]&ok;out['x'].setdefault(q,{})[k+c+p]=[r1(100*w[z&ym[y]&pos].sum()/w[z&ym[y]].sum()) for y in Y]
for (k,c),m in masks.items():
    if k=='DSUPER': continue
    ok=~pd.isna(d[k].astype(object).to_numpy())
    for p in 'AB':
        s0=masks['DSUPER',p];both=masks['DSUPER','A']|masks['DSUPER','B']
        out['xs'][k+c+p]=[[r1(100*(m&s0&ym[y]).sum()/(ok&s0&ym[y]).sum()) for y in Y],[r1(100*(m&s0&ym[y]).sum()/(m&both&ym[y]).sum()) for y in Y]]
# 결과표와 맞는지
IT=pd.read_csv(S/'item_rates.csv',encoding='utf-8-sig');IT=IT[IT.scope=='all'].set_index(['item','year'])['weighted_pct'];G=pd.read_csv(W/'1_문항별_격차_3개년.csv',encoding='utf-8-sig');G=G[G['범위']=='전체'].set_index(['문항','연도'])
bad=[(q,y) for q in items for i,y in enumerate(Y) if out['item'][q]['a'][i] is not None and (abs(out['item'][q]['a'][i]-IT[q,y])>.051 or abs(out['item'][q]['g']['DSUPERA'][i]-G.loc[(q,y),'실무자'])>.051 or abs(out['item'][q]['g']['DSUPERB'][i]-G.loc[(q,y),'관리자'])>.051)]
assert not bad,bad
for q in items:
    out['item'][q]['gap']=[r1(G.loc[(q,y),'격차']) if (q,y) in G.index else None for y in Y];out['item'][q]['or']=[round(float(G.loc[(q,y),'오즈비']),2) if (q,y) in G.index else None for y in Y]
I=pd.read_csv(S/'indices.csv',encoding='utf-8-sig');I=I[I.scope=='all'].pivot(index='index',columns='year',values='weighted_pct')
out['idx']={k:[r1(I.loc[k,y]) for y in Y] for k in ('GSI','EXI','EEI','EEI_Sup','EEI_Lead','EEI_Intr','PCI')}
KN=pd.read_csv(B/'부서_한글이름.csv',dtype=str,encoding='utf-8-sig').fillna('').set_index('코드');R=pd.read_csv(W/'3_부서별_격차와_만족_123곳.csv',encoding='utf-8-sig')
out['dept']={r['부서']:dict(n=KN.loc[r['부서'],'한글이름'],al=KN.loc[r['부서'],'다른이름'].split(),en=r['이름'],ag=r['기관'],c=[int(r['n_실무자']),int(r['n_관리자'])],sat=r1(r.Q72),voice=r1(r['Q25_실무자']),voicem=r1(r['Q25_관리자']),gap=r1(r['격차']),se=r1(1.96*r['격차_SE']),rec=r1(r.Q17),att=r1(r.Q88),sur=r1(r.Q47),rg=int(r['격차순위']),rs=int(r['만족낮은순위'])) for _,r in R.iterrows()}
A=pd.read_csv(W/'8_기관30곳_3개년.csv',encoding='utf-8-sig');out['ag']={}
for k,g in A.groupby('기관'):
    g=g.set_index('연도');out['ag'][k]=dict(n=AG[k],en=g['이름'].iloc[0],sat=[r1(g.loc[y,'만족']) for y in Y],gap=[r1(g.loc[y,'격차']) for y in Y],rs=[int(g.loc[y,'만족낮은순위']) for y in Y],rg=[int(g.loc[y,'격차순위']) for y in Y])
V=pd.read_csv(W/'7_합본_회귀_부서123곳.csv',encoding='utf-8-sig').set_index(['문항','연도','대상'])
out['reg']={q:[[r1(V.loc[(q,y,'미상 포함'),k]) for k in ('그냥비교','맞춘뒤','하한','상한')]+[r1(V.loc[(q,y,'모두 답한 사람'),'맞춘뒤'])] for y in Y] for q in V.index.get_level_values(0).unique()}
q9=pd.read_csv(S/'q91.csv',encoding='utf-8-sig').dropna(subset=['category']);out['tele']=[[r1(100*q9[(q9.year==y)&(q9.category==c)].w.sum()/q9[q9.year==y].w.sum()) for c in (1,2,3,4)] for y in Y]
out['q16']=[[X.loc[f'Q16_{k}','한글 요약'],[r1(IT[f'Q16_{k}',y]) for y in Y]] for k in range(1,7)]
out['map']={str(r['2022 원본']):k for k,r in X.iterrows() if str(r['2022 원본']).startswith('Q') and k.startswith('Q') and '_' not in k}
out['cnt']={'n':[int((yr==y).sum()) for y in Y],'rate':[35,39,41],'target':[1582112,1609839,1645841]}
(B/'답변표.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('숫자표',len(json.dumps(out,ensure_ascii=False))//1000,'천 자, 질문',len(items),'부서',len(out['dept']),'기관',len(out['ag']))
print(json.dumps(out['demo']['DRNO'],ensure_ascii=False));print(json.dumps(out['item']['Q72'],ensure_ascii=False)[:900]);print(out['q16'],out['tele'],out['reg']['Q25'])
