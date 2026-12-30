# -*- coding: utf-8 -*-
# 공식 자료 카드(원고/07_공식자료.md)와 코드북, 기관별 응답률 표를 읽어 공식자료.json을 만든다. 카드의 숫자가 적힌 쪽에 실제로 없으면 멈춘다.
import re,json,os,glob
P=os.path.dirname(os.path.abspath(__file__))+'/';T=P+'공식자료_글/';rd=lambda g:open(glob.glob(T+g)[0],encoding='utf-8').read()
DOC={'T24':('02*','2024 기술보고서'),'M24':('01*','2024 정부 전체 보고서'),'S24':('03*','2024 인사관리처 직원 결과 요약'),'I24':('2024*Guide*','2024 지수 설명서'),'I23':('2023*Guide*','2023 지수 설명서'),'C22':('2022*Codebook*','2022 코드북'),'C23':('2023*Codebook*','2023 코드북'),'C24':('2024*Codebook*','2024 코드북'),'R22':('2022*Read*','2022 데이터 안내문'),'R24':('2024*Read*','2024 데이터 안내문')}
TX={k:rd(v[0]) for k,v in DOC.items()}
def page(k,n):
    if n=='0':return TX[k]
    m=re.search(r'\[%s쪽\](.*?)(?=\[%d쪽\]|\Z)'%(n,int(n)+1),TX[k],re.S);assert m,(k,n);return m[1]
num=lambda t:set(str(float(x)) for x in re.findall(r'\d+(?:\.\d+)?',re.sub(r'(?<=\d),(?=\d{3})','',t)))
WORD={'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10}
C=[];bad=[]
for b in re.split(r'\n@',open(P+'원고/07_공식자료.md',encoding='utf-8').read())[1:]:
    L=b.strip().split('\n');k,t=L[0].split(' ',1);f={l[0]:l[2:].strip() for l in L[1:]}
    src=[];body=''
    for x in f['F'].split(';'):
        d,ps=x.split();src.append(DOC[d][1]+('' if ps=='0' else ' '+'·'.join(ps.split(','))+'쪽'));body+=' '.join(page(d,n) for n in ps.split(','))+' '
    have=num(body)|{str(float(v)) for w,v in WORD.items() if re.search(r'\b%s\b'%w,body,re.I)}|num(f.get('K',''))
    miss=[n for n in num(f['H']+' '+f['D']+' '+f['X'])-have if float(n) not in(2022,2023,2024)]
    if miss:bad.append((k,miss))
    c=dict(id=k,t=t,h=f['H'],d=f['D'],x=f['X'],src=', '.join(src),q=[x.strip() for x in f['Q'].split(' / ')])
    if 'N' in f:c['n']=int(f['N'])
    C.append(c)
assert not bad,('적힌 쪽에 없는 숫자',bad)
# --- 질문 원문: 3년 코드북에서 문장, 보기, 분류를 뽑는다. 질문은 문장이 같은 것끼리 잇는다 ---
TB=json.load(open(P+'답변표.json',encoding='utf-8'))
def book(k):
    o={}
    for l in TX[k].split('\n'):
        a=[x.strip() for x in l.split('|')]
        if len(a)>3 and re.fullmatch(r'Q\d+',a[0]):
            q=o.setdefault(a[0],dict(e=a[1],o=[],g=''))
            if a[1].startswith('Item has been redacted'):q['r']=1;continue
            if a[3] and a[3] not in q['o']:q['o'].append(a[3])
            for z in a[4:]:
                if re.search(r'Index|Dimension|:|Experience',z) and k!='C22':q['g']=z.replace('Performance Dimension: ','')
    return o
B={y:book('C'+str(y)[2:]) for y in(2022,2023,2024)}
SC={'Strongly Agree':'매우 그렇다 / 그렇다 / 보통이다 / 그렇지 않다 / 전혀 그렇지 않다','Very Satisfied':'매우 만족 / 만족 / 보통 / 불만족 / 매우 불만족','Very Good':'매우 좋음 / 좋음 / 보통 / 나쁨 / 매우 나쁨','Always':'항상 / 대부분 / 가끔 / 드물게 / 전혀'}
nz=lambda t:re.sub(r'[^a-z]','',t.lower());old={v:k for k,v in TB['map'].items()};I={};odd=[]
for q,v in B[2024].items():
    if q not in TB['item'] or v.get('r'):continue
    a23=B[2023].get(q);n23=q if a23 and nz(a23['e'])==nz(v['e']) else next((k for k,z in B[2023].items() if nz(z['e'])==nz(v['e'])),None);n22=old.get(q)
    e22=B[2022][n22]['e'] if n22 else None
    if not n23:odd.append((q,2023,a23 and a23['e'],v['e']))
    if n22 and nz(e22)!=nz(v['e']):odd.append((q,n22,e22,v['e']))
    s=[SC[o] for o in v['o'] if o in SC];dk=[{'Do Not Know':'모름','No Basis to Judge':'판단할 근거 없음','There have been no recent hires in my work unit':'최근 새로 온 직원 없음'}[o] for o in v['o'] if o in('Do Not Know','No Basis to Judge','There have been no recent hires in my work unit')]
    assert len(s)==1,(q,v['o']);I[q]=[v['e'],n22,n23,s[0]+(' / '+dk[0] if dk else ''),v['g'],e22 if e22 and nz(e22)!=nz(v['e']) else None]
print('질문 원문',len(I),'문장이 달라진 것',*odd,sep='\n  ')
# --- 기관별 응답률 (2024 기술보고서 표 5, 24~26쪽) ---
Rt={}
for n in('24','25','26'):
    for m in re.finditer(r'^\s*(.+?)\*{0,2}\s+([\d,]{2,})\s+(\d+\.\d)%\s*$',page('T24',n),re.M):Rt[re.sub(r'\*','',m[1]).strip()]=[int(m[2].replace(',','')),float(m[3])]
ag={v['en']:v['n'] for v in TB['ag'].values()};lost=[e for e in ag if e not in Rt];assert not lost,lost
rate=[[ag[e]]+Rt[e] for e in ag]+[['국방부 전체']+Rt['Department of Defense, Overall']];assert Rt['Governmentwide']==[674207,41.0]
# --- 공식 보고서 값과 우리 계산 값을 맞춰 본다 (반올림한 정수와 0.6점 안이면 같은 것으로 본다) ---
p5=page('M24','5');chk=[(v,q) for blk in re.split(r'(?=\b\d\d%)',p5) for v in re.findall(r'^(\d\d)%',blk) for q in re.findall(r'\(Q\.\s*(\d+)\)',blk)]
diff=[(q,int(v),TB['item']['Q'+q]['a'][2]) for v,q in chk if abs(TB['item']['Q'+q]['a'][2]-int(v))>.6]
of={'GSI':(62,64,65),'EEI':(71,72,73),'EEI_Sup':(80,80,81),'EEI_Lead':(59,61,63),'EEI_Intr':(73,74,75),'PCI':(84,84,84)}
d2=[(k,o,TB['idx'][k]) for k,o in of.items() if any(abs(a-b)>.6 for a,b in zip(o,TB['idx'][k]))]
print('공식 값과 비교: 질문',len(chk),'개 중 다른 것',diff,'지수',len(of),'개 중 다른 것',d2)
C.append(dict(id='G46',t='우리 계산과 공식 보고서 비교',h=f'공식 보고서의 숫자와 우리 계산이 맞아요.',d=f'2024년 공식 보고서에 나온 질문 {len(chk)}개와 3년치 지수 {len(of)}개를 비교했더니 모두 반올림 차이 안에서 같았어요.',x='공식 보고서는 정수로 반올림해서 보여 주고, 우리 발표는 소수 한 자리까지 보여 줘요. 예를 들어 부서가 성과 차이를 알아준다는 답은 공식 47%, 우리 계산 46.6%예요.',src=DOC['M24'][1]+' 5·9·11·13쪽',q=['공식 결과와 숫자가 같아','우리 계산이 맞는지 어떻게 확인했어','공식 보고서와 비교해 봤어','OPM 발표 숫자와 달라','공식 값과 우리 값의 차이','발표 숫자가 공식 숫자랑 왜 조금 달라']))
assert not diff and not d2
# --- 2020~2024년 공식 지수 (정부 전체 보고서 7, 9, 11, 13쪽) ---
H5={}
for n,k,l in(('7','응답률','Governmentwide'),('9','몰입 여건 지수',r'subindices below\)'),('9','리더십 점수','Leaders Lead'),('9','상사 점수','Supervisors'),('11','만족 지수',r'4 items below\)'),('11','직무 만족','Job Satisfaction'),('11','급여 만족','Pay Satisfaction'),('11','조직 만족','Organization Satisfaction'),('11','추천','Recommend Organization'),('13','성과 자신감 지수',r'4 items below\)')):
    H5[k]=[int(x) for x in re.search(l+r'\s+'+r'\s+'.join([r'(\d\d)']*5)+r'\s',page('M24',n)).groups()]
print(H5);assert H5['응답률'][2:]==TB['cnt']['rate'] and H5['만족 지수'][2:]==[62,64,65] and H5['몰입 여건 지수'][2:]==[71,72,73]
json.dump(dict(cards=C,items=I,rate=rate,hist=H5),open(P+'공식자료.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('카드',len(C),'기관 응답률',len(rate),'KB',os.path.getsize(P+'공식자료.json')//1024)
