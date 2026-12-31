# -*- coding: utf-8 -*-
# 전처리 전 원본 CSV 3개를 모두 읽어 답 개수를 세고, 전처리 뒤 비율과 나란히 놓는다. 한 줄씩의 답은 내보내지 않고 센 결과만 저장한다.
# 이직 관련 칼럼(DLEAVING)은 주제 범위가 아니어서 넣지 않는다.
import pandas as pd,json,csv,os
from concurrent.futures import ProcessPoolExecutor
G=os.path.dirname(os.path.abspath(__file__))+'/';D=G+'../분석 데이터/';V=D+'FEVS_team_v2/step0_v2/'
RAW={2022:'2022/2022_OPM_FEVS_PRDF_revised.csv',2023:'2023/2023_OPM_FEVS_PRDF_Redacted.csv',2024:'2024/2024_OPM_FEVS_PRDF_rv20261007.csv'}
SKIP={'RandomID','POSTWT','Year','DLEAVING','level1'}
def one(y):
    d=pd.read_csv(D+'FEVS/'+RAW[y],dtype=str,keep_default_na=False,encoding='utf-8-sig');w=pd.to_numeric(d.POSTWT);o={}
    for c in d.columns:
        if c in SKIP:continue
        s=d[c].str.strip();n=s.value_counts();o[c]=(n.to_dict(),w.groupby(s).sum().to_dict())
    lv=d.level1.str.strip() if 'level1' in d else None
    return y,len(d),list(d.columns),o,int(d.RandomID.nunique()),(int(lv[lv!=''].nunique()),int((lv=='').sum())) if lv is not None else None,int((d.replace(r'^\s*$','',regex=True)=='').sum().sum())
if __name__=='__main__':
    with ProcessPoolExecutor(3) as ex:R={r[0]:r for r in ex.map(one,RAW)}
    cw=list(csv.DictReader(open(V+'crosswalk.csv',encoding='utf-8-sig')));dd=list(csv.DictReader(open(V+'data_dictionary.csv',encoding='utf-8-sig')))
    DEMO={'DRNO':'인종','DHISP':'히스패닉 여부','DDIS':'장애 여부','DAGEGRP':'나이','DSUPER':'직급','DFEDTEN':'근속','DSEX':'성별','DMIL':'군 복무 여부'}
    rows=[];J={'q':{},'d':{},'y':{}};aft=[]
    for x in cw:
        u=x['통합 변수']
        if 'LEAV' in u or u in('RandomID','POSTWT','year','agency','level1'):continue
        for i,y in enumerate(RAW):
            r=x[f'{y} 원본'].strip()
            if r not in R[y][3]:continue
            n,w=R[y][3][r];tot=R[y][1]
            for v in sorted(n,key=lambda v:(v=='',v)):rows.append([y,r,u,x['한글 요약'],v or '빈칸',n[v],round(100*n[v]/tot,2)])
            if u in DEMO:J['d'].setdefault(u,{})[y]=n
            elif set(n)<={'1','2','3','4','5','X',''}and '3' in n and u!='Q91':
                a=[n.get(k,0) for k in ('1','2','3','4','5','X','')];ws=[w.get(k,0) for k in '12345'];t=sum(ws);nv=sum(a[:5])
                g=lambda L,T:round(100*sum(L)/T,1);J['q'].setdefault(u,{'t':x['한글 요약'],'r':{},'c':{},'w':{}});q=J['q'][u];q['r'][y]=r;q['c'][y]=a;q['w'][y]=[g(ws[3:],t),g(ws[2:3],t),g(ws[:2],t)]
                aft.append([y,r,u,x['한글 요약'],nv,a[5],a[6],g(a[3:5],nv),*q['w'][y]])
    for y in RAW:J['y'][y]=dict(rows=R[y][1],cols=len(R[y][2]),ids=R[y][4],level=R[y][5],blank=R[y][6])
    P=G+'데이터/';W=lambda f,h,L:(lambda k:(k.writerow(h),k.writerows(L)))(csv.writer(open(P+f,'w',encoding='utf-8-sig',newline='')))
    W('1_전처리전_원본_답개수.csv',['연도','원본 칼럼','전처리 뒤 칼럼','내용','원본에 적힌 값','답 개수','전체 중 비율(%)'],rows)
    W('2_전처리후_비율.csv',['연도','원본 칼럼','전처리 뒤 칼럼','내용','1~5점 답 개수','모름(X)','빈칸','긍정 비율 그대로(%)','긍정 비율 가중치 적용(%)','보통 가중치 적용(%)','부정 가중치 적용(%)'],aft)
    W('3_질문번호_연결표.csv',['전처리 뒤 칼럼','내용','2022 원본','2023 원본','2024 원본','값','X의 뜻','비교 결과'],[[x[k] for k in ('통합 변수','한글 요약','2022 원본','2023 원본','2024 원본','공개 척도','X 의미','대조 결과')] for x in cw if 'LEAV' not in x['통합 변수']])
    dk=list(dd[0]);W('4_전처리후_칼럼_설명.csv',dk,[[x[k] for k in dk] for x in dd if 'LEAV' not in x[dk[0]].upper() and '이직' not in x[dk[1]]])
    J['after']=dict(rows=sum(R[y][1] for y in RAW),cols=len(dd));json.dump(J,open(P+'전처리전후.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    T=json.load(open(G+'답변표.json',encoding='utf-8'))['item'];bad=[(u,i,q['w'][y],T[u]['a'][i]) for u,q in J['q'].items() if u in T for i,y in enumerate(RAW) if y in q['w'] and T[u]['a'][i] is not None and abs(q['w'][y][0]-T[u]['a'][i])>.051]
    chk={(int(x['year']),x['item']):x for x in csv.DictReader(open(V+'item_rates.csv',encoding='utf-8-sig')) if x['scope']=='all'};b2=[(u,y) for u,q in J['q'].items() for y in q['c'] if (y,u) in chk and int(chk[y,u]['valid_n'])!=sum(q['c'][y][:5])]
    print(J['y'],J['after'],'질문',len(J['q']),'원본 줄',len(rows),'숫자표와 다름',bad[:5],len(bad),'정리표와 다름',b2[:5]);assert all(sum(v)==R[y][1] for q in J['q'].values() for y,v in q['c'].items())
