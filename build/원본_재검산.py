# 전처리 파일을 쓰지 않고 OPM 원본 CSV 3개만으로 Step 1 재계산 (문항 연결표만 참조)
import warnings;warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,json
F='/Volumes/WD/Ai /프로젝트 2/분석 데이터/FEVS/'
P={2022:F+'2022/2022_OPM_FEVS_PRDF_revised.csv',2023:F+'2023/2023_OPM_FEVS_PRDF_Redacted.csv',2024:F+'2024/2024_OPM_FEVS_PRDF_rv20261007.csv'}
X=pd.read_csv('data/FEVS_team_v2/step0_v2/crosswalk.csv',encoding='utf-8-sig')
X=X[X['통합 변수'].str.fullmatch(r'Q\d+')&(X['통합 변수']!='Q91')]
def ok(v): return isinstance(v,str) and v.startswith('Q')
IX=dict(GSI=['Q46','Q70','Q71','Q72'],EXI=['Q86','Q87','Q88','Q89','Q90'],Intr=['Q2','Q3','Q4','Q6','Q7'],Sup=['Q48','Q50','Q51','Q52','Q54'],Lead=['Q57','Q58','Q59','Q61','Q62'])
E123=set(pd.read_csv('/Volumes/WD/Ai /프로젝트 2/Step1_문제발견/결과표/3_부서별_격차와_만족_123곳.csv')['부서'])
DM=['DAGEGRP','DFEDTEN','DSEX','DRNO','DHISP']; out={}; ag={}
for y,p in P.items():
    m={r['통합 변수']:r[f'{y} 원본'] for _,r in X.iterrows() if ok(r[f'{y} 원본'])}
    d=pd.read_csv(p,dtype=str,low_memory=False,keep_default_na=False)
    w=d.POSTWT.astype(float).values; o=out[y]={'n':len(d),'level1칼럼':'level1' in d.columns}
    A=(d.DSUPER.str.strip()=='A').values;B=(d.DSUPER.str.strip()=='B').values
    v={}
    for q,c in m.items():
        x=pd.to_numeric(d[c].str.strip(),errors='coerce').values; k=(x>=1)&(x<=5); v[q]=(k,x>=4)
    r=lambda q,s: 100*w[v[q][0]&v[q][1]&s].sum()/w[v[q][0]&s].sum()
    al=np.ones(len(d),bool)
    t={k:np.mean([r(q,al) for q in s]) for k,s in IX.items()};t['EEI']=np.mean([t['Intr'],t['Sup'],t['Lead']]);o['지수']={k:round(z,2) for k,z in t.items()}
    com=[q for q in v if X.set_index('통합 변수').loc[q,['2022 원본','2023 원본','2024 원본']].map(ok).all()]
    G={q:r(q,B)-r(q,A) for q in com};rk=sorted(G,key=G.get,reverse=True)
    o['Q50']=(round(r('Q50',A),2),round(r('Q50',B),2),round(G['Q50'],2));o['공통문항']=len(com);o['상위3']=[(q,round(r(q,A),2),round(r(q,B),2),round(G[q],2)) for q in rk[:3]]
    # 회귀: 완전응답, 고정효과(2022·23 기관, 2024 부서)
    D=d[DM].apply(lambda s:s.str.strip()); comp=(A|B)&(D!='').all(axis=1).values
    miss=d['DMIL'].str.strip()!='' if 0 else None
    grp=pd.factorize((d.level1 if y==2024 else d.agency).str.strip())[0]
    if y==2024: comp&=d.level1.str.strip().isin(E123).values
    o['회귀']={}
    for q in('Q25','Q17','Q88','Q45','Q72','Q47','Q50','Q44'):
        s=comp&v[q][0]; ww=w[s];g=grp[s]; yv=100.*v[q][1][s]
        Z=np.column_stack([B[s].astype(float)]+[pd.get_dummies(D[c][s],drop_first=True,dtype=float).values for c in DM]+[yv])
        raw=np.average(yv[B[s]],weights=ww[B[s]])-np.average(yv[A[s]],weights=ww[A[s]])
        sw=np.bincount(g,ww,minlength=g.max()+1)
        for j in range(Z.shape[1]): Z[:,j]-=(np.bincount(g,ww*Z[:,j],minlength=g.max()+1)/np.where(sw==0,1,sw))[g]
        W=ww[:,None];b=np.linalg.solve(Z[:,:-1].T@(W*Z[:,:-1]),Z[:,:-1].T@(ww*Z[:,-1]));o['회귀'][q]=(int(s.sum()),round(raw,2),round(b[0],2))
    a=d.agency.str.strip().values; R=[]
    for c in np.unique(a):
        s=a==c;R.append((c,int((s&A).sum()),int((s&B).sum()),r('Q25',s&B)-r('Q25',s&A),r('Q72',s&A)))
    ag[y]=pd.DataFrame(R,columns=['기관','nA','nB','gap','sat'])
    if y==2024:
        l=d.level1.str.strip().values;R=[]
        for c in np.unique(l):
            s=l==c;R.append((c,int((s&A).sum()),int((s&B).sum()),r('Q25',s&B)-r('Q25',s&A),r('Q72',s&A)))
        L=pd.DataFrame(R,columns=['부서','nA','nB','gap','sat']);L.to_pickle('raw_l1.pkl')
for y,o in out.items(): print(y);[print('  ',k,z) for k,z in o.items()]
T=pd.read_csv('/Volumes/WD/Ai /프로젝트 2/Step1_문제발견/결과표/3_부서별_격차와_만족_123곳.csv').set_index('부서').join(L.set_index('부서'))
print('123곳 최대 차이',abs(T.격차-T.gap).max(),abs(T.Q72-T.sat).max(),len(T))
E=T;g=set(E.nlargest(31,'gap').index);s=set(E.nsmallest(31,'sat').index);print('31곳 겹침',len(g&s),'10곳',set(E.nlargest(10,'gap').index)&set(E.nsmallest(10,'sat').index),'r',round(np.corrcoef(E.gap,E.sat)[0,1],3))
c=set(ag[2022].기관)&set(ag[2023].기관)&set(ag[2024].기관);print('공통 기관',len(c))
for y,t in ag.items():
    t['nm']=y;u=t[t.기관.isin(c)&(t.nA>=300)&(t.nB>=80)].set_index('기관')
    n=len(u);k=round(n/4)
    print(y,'기관',n,'상위/하위',k,'겹침',len(set(u.nlargest(k,'gap').index)&set(u.nsmallest(k,'sat').index)),'우연',round(k*k/n,2),'r',round(np.corrcoef(u.gap,u.sat)[0,1],3),'하위',u.nsmallest(k,'sat').round(1)[['gap','sat']].to_dict('index'))
pd.concat(ag.values()).to_pickle('raw_ag.pkl')
