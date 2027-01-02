# -*- coding: utf-8 -*-
"""질문 챗봇이 '17곳에 들어가?', '무엇부터 해?', '어디서 배워?'에 답할 부서별 표(부서제안.json)를 Step 5 결과표에서 만든다. 발표 화면과 같은 값이다."""
import os,re,json,subprocess,pandas as pd
P=os.path.dirname(os.path.abspath(__file__))+'/';S=P+'../Step5_부서별제안/결과표/';F=P+'../발표/만드는파일/';K=['소통','성과 관리','일하는 과정','리더십'];rd=lambda n:pd.read_csv(S+n,encoding='utf-8-sig')
x=rd('7_최종_부서123곳.csv').fillna({'먼저':'','순위로 먼저':''});b=json.load(open(S+'기준값.json'));p=rd('8_제안근거_부서123곳.csv').fillna('').set_index('이름');m=rd('11_배울곳_세부질문.csv').fillna('').set_index('이름')
js=open(F+'block5.js',encoding='utf-8').read();ex=js[js.index("EX5={")+4:js.index("},\nCN5=")+1];do=js[js.index("DO5=[")+4:js.index("]],\nN5=")+2]
EX,DO=json.loads(subprocess.run(['node','-e',f'console.log(JSON.stringify([{ex},{do}]))'],capture_output=True,text=True,check=True).stdout)
def both(r):  # build_talk.py의 both5와 같다
    if not r['먼저']:return []
    o=[r['먼저']]+[k for k in r['순위로 먼저'].split(' · ') if k!=r['먼저']];z=sorted([k for k in K if r[k+'_문제']],key=lambda k:-(r[k]-b['all'][K.index(k)])/b['sd'][K.index(k)])
    if len(o)==1 and r['먼저_유지']<80 and len(z)>1:o.append(z[1])
    return [K.index(k) for k in o]
D={}
for _,r in x.iterrows():
    n=r['이름'];L=[]
    for k in K:
        q=p.loc[n,k+'_세부'] if k+'_세부' in p else '';own=float(p.loc[n,k+'_세부유지'] or 0)>=80 if q else False
        use=own and q!={'소통':'Q25','성과 관리':'Q17','일하는 과정':'Q41'}.get(k);w=m.loc[n,q+'_곳'] if use else p.loc[n,k+'_배울곳'];v=m.loc[n,q+'_비율'] if use else p.loc[n,k+'_배울비율'];L.append([w,round(float(v or 0),1),q if use else ''] if w else 0)
    D[r['level1']]=dict(m=int(r['몇 기준']),f=both(r),v=[round(r[k]+1e-9,1) for k in K],l=L,a={k:v for k,v in EX.get(n,{}).items()})
o=dict(k=K,all=[round(v+1e-9,1) for v in b['all']],do=[d[0] for d in DO[:4]],who=[d[1] for d in DO[:4]],d=D)
assert sum(d['m']>=3 for d in D.values())==17 and len(D)==123
json.dump(o,open(P+'부서제안.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'));print('부서',len(D),'KB',os.path.getsize(P+'부서제안.json')//1024,D['FS00'] if 'FS00' in D else list(D.items())[0])
