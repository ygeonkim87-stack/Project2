# -*- coding: utf-8 -*-
"""섞어 묻는 숫자 질문에 답할 계산표(계산표.json)를 원본에서 만든다. 한 사람씩의 답은 넣지 않고 센 비율만 넣는다.
기준: POSTWT 가중치, '모름'과 빈칸 제외. 그렇다=4~5점, 아니다=1~2점. 경영진은 두 질문(Q57·Q62) 평균으로 4점 이상, 2점 이하. 답이 100건보다 적으면 비운다."""
import sys,os,json,itertools,numpy as np,pandas as pd
P=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,P+'../Step4_좋은상사')
from 자료읽기 import load
IT=['Q72','Q25','Q17','Q41','L','Q52','Q50','Q69','Q45','Q60','Q13','Q5','Q71','Q88','Q70'];Y=[2022,2023,2024]
d,_=load([q for q in IT if q!='L']+['Q57','Q62']);d['L']=d[['Q57','Q62']].mean(axis=1,skipna=False)
w=d.w.to_numpy(float);V=d[IT].to_numpy(float);ok=~np.isnan(V);W=ok*w[:,None];pos=(V>=4)*W;neg=(V<=2)*W;yr=d.year.to_numpy()
DM=[('DSUPER','AB'),('DAGEGRP','AB'),('DFEDTEN','ABC'),('DSEX','AB'),('DRNO','ABCD')];T=json.load(open(P+'답변표.json',encoding='utf-8'));MIN=100
def key(c,v):  # 비어 있으면 0
    a=d[c].fillna('').to_numpy(str);o=np.zeros(len(a),int)
    for i,x in enumerate(v):o[a==x]=i+1
    return o
K={c:key(c,v) for c,v in DM}
def rates(g,n):
    """묶음 번호 g(0..n-1, -1은 뺌)마다 [그렇다, 아니다]를 10배 한 정수로, 답한 수와 함께 준다"""
    m=g>=0;h=g[m];c=np.stack([np.bincount(h,ok[m,j],n) for j in range(len(IT))],1);s=[np.stack([np.bincount(h,a[m,j],n) for j in range(len(IT))],1) for a in(pos,neg,W)]
    with np.errstate(all='ignore'):r=[np.where(c>=MIN,np.floor(1000*x/s[2]+.5+1e-9),-1).astype(int) for x in s[:2]]
    return np.stack(r,2).reshape(n,-1),c
G={}
for r in range(4):
    for S in itertools.combinations(range(5),r):
        if r==3 and 0 not in S:continue
        size=[len(DM[i][1]) for i in S];n=3*int(np.prod(size,dtype=int));g=yr-2022
        for i,z in zip(S,size):
            k=K[DM[i][0]];g=np.where((k>0)&(g>=0),g*z+k-1,-1)
        R,c=rates(g,n)
        for j,(y,*t) in enumerate(itertools.product(Y,*[DM[i][1] for i in S])):
            a=''.join('SATXR'[i]+v for i,v in zip(S,t)) or 'all';G.setdefault(a,[]).append([int(c[j].max())]+R[j].tolist())
# 부서(2024년)와 기관(3년)
dc=list(T['dept']);dx={c:i for i,c in enumerate(dc)};L=d.level1.map(dx).fillna(-1).to_numpy(int);L[yr!=2024]=-1;ac=list(T['ag']);A=d.agency.map({c:i for i,c in enumerate(ac)}).fillna(-1).to_numpy(int);s=K['DSUPER'];D={};AG={}
for nm,m in(('SA',s==1),('SB',s==2),('all',s>=0)):
    R,c=rates(np.where(m,L,-1),len(dc))
    for i,k in enumerate(dc):D.setdefault(k,{})[nm]=[int(c[i].max())]+R[i].tolist()
    R,c=rates(np.where(m&(A>=0),A*3+yr-2022,-1),len(ac)*3)
    for i,k in enumerate(ac):AG.setdefault(k,{})[nm]=[[int(c[i*3+y].max())]+R[i*3+y].tolist() for y in range(3)]
# 조건: 한 질문에 그렇다/아니다로 답한 사람이 다른 질문에 어떻게 답했나. 부서별로는 상사를 믿는 실무자만
C={};CD={}
for j,q in enumerate(IT):
    for lv,a in(('P',V[:,j]>=4),('N',V[:,j]<=2)):
        for nm,m in(('all',s>=0),('SA',s==1),('SB',s==2)):
            R,c=rates(np.where(a&m,yr-2022,-1),3);C[q+lv+nm]=[[int(c[y].max())]+R[y].tolist() for y in range(3)]
R,c=rates(np.where((V[:,IT.index('Q52')]>=4)&(s==1),L,-1),len(dc))
for i,k in enumerate(dc):CD[k]=[int(c[i].max())]+R[i].tolist()
# 이미 확인한 숫자와 같은지 대조
bad=[]
def same(a,b,t):
    if b is not None and a>=0 and abs(a/10-b)>.051:bad.append((t,a/10,b))
for j,q in enumerate(IT):
    if q=='L':continue
    for y in range(3):
        same(G['all'][y][1+2*j],T['item'][q]['a'][y],q);same(G['all'][y][2+2*j],T['item'][q]['neg'][y],q+'-')
        for a,b in(('SA','DSUPERA'),('SB','DSUPERB'),('AA','DAGEGRPA'),('TC','DFEDTENC'),('XB','DSEXB'),('RB','DRNOB')):same(G[a][y][1+2*j],T['item'][q]['g'][b][y],q+a)
        if q in T['x']:
            for a,b in(('SAXB','DSEXBA'),('SBAA','DAGEGRPAB'),('SATB','DFEDTENBA')):same(G[a][y][1+2*j],T['x'][q][b][y],q+a)
for k in dc:same(D[k]['SA'][1],T['dept'][k]['sat'],k);same(D[k]['SA'][1+2*IT.index('Q25')],T['dept'][k]['voice'],k+'voice');same(D[k]['SA'][1+2*IT.index('Q17')],T['dept'][k]['rec'],k+'rec')
# 결재는 발표의 부서 표가 소수 둘째 자리에서 한 번 더 반올림한 값이라 0.1 다른 곳이 있다. 화면과 같게 맞춘다
n=0
for k in dc:
    i=1+2*IT.index('Q41');a=D[k]['SA'][i];b=round(T['dept'][k]['apr']*10);assert abs(a-b)<=1,k;n+=a!=b;D[k]['SA'][i]=b
print('결재 반올림을 화면에 맞춘 부서',n)
for k in ac:
    for y in range(3):
        if T['ag'][k]['sat'][y] is not None:same(AG[k]['SA'][y][1],T['ag'][k]['sat'][y],k)
print('대조에서 다른 값',len(bad),bad[:12])
q52,q72=IT.index('Q52'),0;r=C['Q52PSA'];print('상사를 믿는 실무자의 만족·불만',[(x[1]/10,x[2]/10,x[0]) for x in r])
json.dump(dict(it=IT,g=G,d=D,a=AG,c=C,cd=CD),open(P+'계산표.json','w'),separators=(',',':'));print('묶음',len(G),'KB',os.path.getsize(P+'계산표.json')//1024)
assert len(bad)==0
