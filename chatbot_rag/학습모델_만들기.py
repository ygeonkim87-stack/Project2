# 학습 2단계: 로지스틱 회귀로 '질문 → 장'을 학습하고, 브라우저에서 바로 쓰게 작게 줄여 학습모델.json으로 저장한다.
# 쓰는 법: python 학습모델_만들기.py (scikit-learn이 있는 파이썬)
import json,os,base64,subprocess,tempfile,numpy as np,scipy.sparse as sp
from sklearn.linear_model import LogisticRegression
P=os.path.dirname(os.path.abspath(__file__))+'/';f=tempfile.mktemp('.json');print(subprocess.run(['node',P+'학습모델_만들기.js',f],capture_output=True,text=True).stdout.strip());D=json.load(open(f));os.remove(f)
y=np.array([d['y'] for d in D]);df={}
for d in D:
    for g in set(d['g']):df[g]=df.get(g,0)+1
G=sorted(g for g,n in df.items() if n>1);ix={g:i for i,g in enumerate(G)};idf=np.array([np.log((1+len(D))/(1+df[g]))+1 for g in G])
r,c,v=[],[],[]
for i,d in enumerate(D):
    t={}
    for g in d['g']:
        if g in ix:t[ix[g]]=t.get(ix[g],0)+1
    z={k:(1+np.log(n))*idf[k] for k,n in t.items()};L=np.sqrt(sum(a*a for a in z.values())) or 1
    for k,a in z.items():r.append(i);c.append(k);v.append(a/L)
X=sp.hstack([sp.csr_matrix((v,(r,c)),shape=(len(D),len(G))),sp.csr_matrix(np.array([d['v'] for d in D]))]).tocsr()
m=LogisticRegression(C=30,max_iter=1000).fit(X,y);U,s,V=np.linalg.svd(m.coef_,full_matrices=False);K=80;A=U[:,:K]*s[:K];B=V[:K]
def q8(M):
    k=np.abs(M).max(1);k[k==0]=1;return base64.b64encode(np.round(M/k[:,None]*127).astype(np.int8).tobytes()).decode(),[float('%.5g'%(x/127)) for x in k]
a,ak=q8(A);b,bk=q8(B);json.dump(dict(n=len(D),cls=list(m.classes_),k=K,grams='|'.join(G),idf=[round(x,2) for x in idf],a=a,ak=ak,b=b,bk=bk,c=[round(x,4) for x in m.intercept_]),open(P+'학습모델.json','w'),ensure_ascii=False,separators=(',',':'))
print('글자 조각',len(G),'남은 정보',round(float((s[:K]**2).sum()/(s**2).sum()),3),'크기 KB',os.path.getsize(P+'학습모델.json')//1024)
