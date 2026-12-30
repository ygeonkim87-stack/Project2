# 사이트의 딥러닝 모델(bge-m3)이 읽은 뜻으로 로지스틱 회귀를 학습해 사이트가 쓸 deep.json을 만든다.
# 쓰는 법: python 딥러닝_만들기.py 뜻.json 저장할곳/deep.json   (뜻.json: 사이트 /api/vec 에서 받은 [{s, v}] 모음)
import json,sys,base64,numpy as np
from sklearn.linear_model import LogisticRegression
D=json.load(open(sys.argv[1]));X=np.array([d['v'] for d in D],float);X/=np.linalg.norm(X,axis=1,keepdims=True);y=[d['s'] for d in D]
m=LogisticRegression(C=20,max_iter=1000).fit(X,y);W=m.coef_;k=np.abs(W).max(1)
json.dump(dict(cls=list(m.classes_),dim=X.shape[1],w=base64.b64encode(np.round(W/k[:,None]*127).astype(np.int8).tobytes()).decode(),k=[float('%.5g'%(x/127)) for x in k],c=[round(float(x),4) for x in m.intercept_]),open(sys.argv[2],'w'),separators=(',',':'))
print('글',len(D),'장',len(m.classes_),'학습한 글 다시 맞히기',round(m.score(X,y),3))
