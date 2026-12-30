# -*- coding: utf-8 -*-
# 한국어 문장 모델(ko-sroberta)이 아는 낱말 조각마다 '뜻 좌표'를 뽑아 작게 줄인다. 발표 파일이 인터넷 없이도 뜻으로 찾게 해 준다.
import os,re,json,base64,sys;os.environ['HF_HUB_OFFLINE']='1'
import numpy as np;from sentence_transformers import SentenceTransformer
P=os.path.dirname(os.path.abspath(__file__))+'/';DIM=int(sys.argv[1]) if len(sys.argv)>1 else 96
m=SentenceTransformer('jhgan/ko-sroberta-multitask');v=m.tokenizer.get_vocab();ks=sorted(v,key=v.get)
ok=[t for t in ks if re.fullmatch(r'(##)?[가-힣]+',t) or re.fullmatch(r'(##)?[a-zA-Z]{2,}',t)]
print('낱말 조각',len(ks),'→',len(ok))
C=P+'시험/_뜻좌표.npy'
if os.path.exists(C):E=np.load(C)
else:E=m.encode([t.replace('##','') for t in ok],batch_size=256,normalize_embeddings=True,show_progress_bar=False);np.save(C,E)
R=json.load(open(P+'챗봇자료.json'));txt=[q for c in R['cards'] for q in c['q']]+[x['q'] for x in R['qa']]+[q for o in R['old'] for q in o['q']]
mu=E.mean(0);U,S,Vt=np.linalg.svd(E[::3]-mu,full_matrices=False);X=(E-mu)@Vt[:DIM].T;print('남은 정보',round(float((S[:DIM]**2).sum()/(S**2).sum()),3))
# 자주 쓰는 조각만 남기고, 한 칸을 1바이트로 줄인다. 낱말의 무게는 화면에서 우리 자료의 질문으로 계산한다
N=int(sys.argv[2]) if len(sys.argv)>2 else 16000
keep=[i for i,t in enumerate(ok) if v[t]<N];X=X[keep];ok=[ok[i] for i in keep];X/=np.linalg.norm(X,axis=1,keepdims=True);X/=np.abs(X).max(1,keepdims=True)
json.dump(dict(dim=DIM,words=' '.join(ok),vec=base64.b64encode(np.round(X*127).astype(np.int8).tobytes()).decode()),open(P+'뜻낱말.json','w'),ensure_ascii=False)
print('크기 KB',os.path.getsize(P+'뜻낱말.json')//1024)
