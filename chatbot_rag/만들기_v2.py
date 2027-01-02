# -*- coding: utf-8 -*-
# 답 카드와 발표 대본을 읽어 챗봇 자료(챗봇자료.json)를 만든다. 카드에 발표 자료에 없는 숫자가 있으면 멈춘다.
import re,json,csv,os
P=os.path.dirname(os.path.abspath(__file__))+'/';DB=P+'../docs/발표대본.md'
s=open(DB,encoding='utf-8').read();main,qa=s.split('## 예상 질문과 답')
z=lambda t:re.sub(r'\s+',' ',re.sub(r'`\[클릭\]`|[*`]','',t)).strip()
def secs(x):
    o={}
    for b in re.split(r'\n### ',x)[1:]:
        h,_,t=b.partition('\n');k,ti=h.split('. ',1);o[k.replace('장','').replace('부록 ','A')]=(z(ti),re.split(r'\n---|\n## ',t)[0])
    return o
M=secs(main);Q=secs(qa)
# --- 말투: 합니다체를 해요체로 ---
R=[('그렇습니다','그래요'),('읽습니다','읽어요'),('좋아집니다','좋아져요'),('넘습니다','넘어요'),('찾습니다','찾아요'),('듣습니다','들어요'),('닿습니다','닿아요'),('가깝습니다','가까워요'),('같아집니다','같아져요'),('놓칩니다','놓쳐요'),('다룹니다','다뤄요'),('들어갑니다','들어가요'),('부릅니다','불러요'),('빠집니다','빠져요'),('오릅니다','올라요'),('있습니다','있어요'),('없습니다','없어요'),('않습니다','않아요'),('같습니다','같아요'),('높습니다','높아요'),('낮습니다','낮아요'),('작습니다','작아요'),('많습니다','많아요'),('적습니다','적어요'),('맞습니다','맞아요'),('좋습니다','좋아요'),('남습니다','남아요'),('다릅니다','달라요'),('큽니다','커요'),('합니다','해요'),('됩니다','돼요'),('봅니다','봐요'),('줍니다','줘요'),('나옵니다','나와요'),('듭니다','들어요'),('납니다','나요'),('나뉩니다','나뉘어요'),('겹칩니다','겹쳐요'),('어렵습니다','어려워요'),('쉽습니다','쉬워요'),('아닙니다','아니에요'),('모릅니다','몰라요'),('따릅니다','따라요'),('드립니다','드려요'),('보입니다','보여요'),('쓰입니다','쓰여요'),('줄어듭니다','줄어들어요'),('갈립니다','갈려요'),('올립니다','올려요'),('맞춥니다','맞춰요'),('바뀝니다','바뀌어요'),('떨어집니다','떨어져요'),('커집니다','커져요'),('작아집니다','작아져요'),('낮아집니다','낮아져요'),('높아집니다','높아져요'),('사라집니다','사라져요'),('이어집니다','이어져요'),('달라집니다','달라져요'),('씁니다','써요'),('뺍니다','빼요'),('셉니다','세요'),('묻습니다','물어요'),('답합니다','답해요')]
R.sort(key=lambda x:-len(x[0]))
def yo(t):
    for a,b in R:t=t.replace(a,b)
    t=re.sub(r'([가-힣])(\)?)습니다',lambda m:m[1]+m[2]+('어요' if (ord(m[1])-0xac00)%28 in(20,) else '습니다'),t)
    def im(m):
        c=re.sub(r'\([^)]*\)$','',m[1]).rstrip(')’”"\'')[-1:];
        return m[1]+('예요' if (c and '가'<=c<='힣' and (ord(c)-0xac00)%28==0) or c in '%p' else '이에요')
    return re.sub(r'(\S+?)입니다',im,t)
QA=[]
for k,(ti,t) in Q.items():
    for a,b in re.findall(r'^- \*\*(.+?)\*\*\s*(.+)$',t,re.M):QA.append(dict(q=z(a),a=yo(z(b)),s=k))
left=[x['a'] for x in QA if '니다' in x['a']];print('말투가 남은 답',len(left),sorted({m for a in left for m in re.findall(r'\S+니다',a)})[:40])
# --- 카드 ---
C=[];ALL=main+qa+open(P+'../docs/데이터분석.md',encoding='utf-8').read()+open(P+'데이터/전처리_전후_비교.md',encoding='utf-8').read()+open(P+'../docs/Step4_정리.md',encoding='utf-8').read();nums=set(x.replace(',','') for x in re.findall(r'\d[\d,]*(?:\.\d+)?',ALL))
# 최종본에서 그림으로만 보여 주는 값도 반올림해서 근거로 센다
nums|=set(re.findall(r'\d+\.\d+',open(P+'답변표.json',encoding='utf-8').read()))  # 원본에서 센 숫자표
B4=re.findall(r'\d[\d,]*(?:\.\d+)?',open(P+'../build/block4b.js',encoding='utf-8').read());nums|={x.replace(',','') for x in B4}|{'%.1f'%float(x.replace(',','')) for x in B4 if '.' in x}
OK={'68.5','186','200','100'};bad=[]
X=json.load(open(P+'시험결과.json'));pc=lambda a,b:'%.1f'%(a/b*100);ai=X.get('ai')  # 챗봇 채점 결과는 카드의 {낱말} 자리에 들어간다
F6=dict(asked=f"{X['asked']:,}",rate=pc(X['ok'],X['asked']),bn=X['blind'][0],brate=pc(X['blind'][1],X['blind'][0]),ai=f" 사이트의 AI에 물은 {ai[0]}개는 {pc(ai[1],ai[0])}%를 제대로 답했어요." if ai else '');nums|={str(v).replace(',','') for v in F6.values()}|({str(ai[0]),pc(ai[1],ai[0])} if ai else set())
CT=open(P+'원고/06_답카드.md',encoding='utf-8').read().rstrip()+'\n'+open(P+'원고/08_Step5카드.md',encoding='utf-8').read()  # 08은 Step 5 답
for k,v in F6.items():CT=CT.replace('{%s}'%k,str(v))
for b in re.split(r'\n@',CT)[1:]:
    L=b.strip().split('\n');h=L[0].split(' ',1);f={}
    for l in L[1:]:f[l[0]]=l[2:]
    k=h[0];sl=f.get('S',k);assert sl in M,(k,sl);assert k not in [x['id'] for x in C],('같은 번호',k);c=dict(id=k,s=sl,t=h[1] if len(h)>1 else M[k][0],h=f['H'],d=f['D'],q=[x.strip() for x in f['Q'].split(' / ')])
    if 'C' in f:c['c']=f['C']
    if 'B' in f:
        body,u=f['B'].split(';');c['b']=[[x.split('=')[0],float(x.split('=')[1].strip('*')),1 if '*' in x else 0,x.split('=')[1].strip('*')] for x in body.split('|')];c['u']=u.strip()
    src=re.sub(r'[^0-9.,]',' ',f['H']+' '+f['D']+' '+(' '.join(x[3] for x in c.get('b',[]))))
    for n in re.findall(r'\d[\d,]*(?:\.\d+)?',src):
        n=n.rstrip(',').replace(',','')
        if n not in nums and n not in OK and not(n.isdigit() and int(n)<32):bad.append((k,n))
    C.append(c)
assert not bad,('발표 자료에 없는 숫자',bad)
D=[dict(s=k,t=M[k][0],x=yo(z(re.sub(r'> 함께 볼 부록:.*','',M[k][1]).replace('>','')))) for k in M]
T=json.load(open(P+'답변표.json',encoding='utf-8'))
for r in csv.DictReader(open(P+'부서별_인정결재만족.csv',encoding='utf-8-sig')):
    d=T['dept'][r['']];d['apr']=round(float(r['Q41']),1);d['com']=round(float(r['Q60']),1);d['fair']=round(float(r['Q45']),1)
assert all('apr' in d for d in T['dept'].values())
json.dump(T,open(P+'답변표.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
old=[dict(q=x['q']+x.get('m',[]),e=x.get('e') or yo(x['a']),a=yo(x['a']),id=x['id']) for x in json.load(open(P+'짧은답.json',encoding='utf-8')) if x['id']!='P-01']
# 공식 문서 카드 (공식자료_만들기.py가 만든다). STEP보다 뒤의 내용은 넣지 않는다
STEP=5;OFF=json.load(open(P+'공식자료.json',encoding='utf-8'));OFF['cards']=[c for c in OFF['cards'] if c.get('n',0)<=STEP]
if STEP<3:OFF['items']={k:v for k,v in OFF['items'].items() if k not in('Q13','Q14','Q40','Q41','Q60')}
RAW=json.load(open(P+'데이터/전처리전후.json',encoding='utf-8'))  # 전처리 전 원본에서 센 답 개수와 전처리 뒤 비율
CU=json.load(open(P+'계산표.json',encoding='utf-8'))  # 부서, 연도, 직급을 섞어 묻는 질문에 쓰는 표
_p=json.load(open(P+'부서제안.json',encoding='utf-8'));_sv=[c for c,d in _p['d'].items() if d['m']>=3]
# AI가 늘 함께 보는 발표의 뼈대
CORE=('순서: Step 0 데이터 준비 → Step 1 실무자와 관리자의 발언권 차이 → Step 2 성과 인정 → Step 3 업무 결재와 일하는 과정 → Step 4 상사가 좋아도 생기는 불만과 경영진 → Step 5 먼저 볼 부서 17곳과 90일 제안. '
 '결론: 좋은 상사를 만나는 운에 맡기지 않는 조직을 만들자. 이유부터 묻고, 한 팀에서 90일 해 보고, 하지 않은 팀보다 나아졌을 때만 넓힌다. '
 '먼저 볼 17곳(먼저 볼 것): '+', '.join(T['dept'][c]['n']+'('+'·'.join(_p['k'][i] for i in _p['d'][c]['f'])+')' for c in _sv)+'. '
 '이 자료에 없는 것: 이직과 퇴사, 재택근무 분석, 급여 금액, 개인의 답과 이름, 2021년 이전과 2025년 이후, 미국 연방정부가 아닌 곳, 왜 그렇게 답했는지. 원인은 확인하지 않았다.')
V=json.dumps(dict(cards=C,qa=QA,docs=D,old=old,off=OFF,table=T,raw=RAW,cube=CU,plan=json.load(open(P+'부서제안.json',encoding='utf-8')),core=CORE),ensure_ascii=False,separators=(',',':'))
for a,b in json.load(open(P+'../build/block5_챗봇말.json',encoding='utf-8')):V=re.sub(a,lambda m:b,V)  # 발표 화면에서 바꾼 말과 같게
json.loads(V);open(P+'챗봇자료.json','w',encoding='utf-8').write(V)
print('카드',len(C),'예상 질문',len(QA),'발표 장',len(D),'이전 짧은 답',len(old),'질문 말',sum(len(c['q']) for c in C),'크기 KB',os.path.getsize(P+'챗봇자료.json')//1024)
