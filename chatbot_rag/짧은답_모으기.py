# -*- coding: utf-8 -*-
"""원고/04_짧은답.md + 발표자 화면의 질문·답 → 짧은답.json"""
import re,json
from pathlib import Path
B=Path(__file__).resolve().parent;out=[]
for l in (B/'원고'/'04_짧은답.md').read_text().splitlines():
    if '=>' not in l or l.startswith('#'): continue
    q,r=l.split('=>');a,id=r.rsplit('@',1);out.append(dict(q=[x.strip() for x in q.split(' / ') if x.strip()],a=a.strip(),id=id.strip()))
have={re.sub(r'\W','',q) for x in out for q in x['q']}
# 앞뒤 화면을 봐야 뜻이 통하는 질문은 뺀다
skip={'왜 2024년만 있나요?','차이가 큰 질문은?','다른 질문의 모름은?','조건을 맞춰도 그런가요?','두 결과는 얼마나 다른가요?','왜 비워 두었나요?','어느 쪽이 맞는 숫자인가요?','빠진 부서는?','누가 대상인가요?','우연히 겹치는 수와 비교하면요?','부서 결과와 왜 다른가요?','다른 질문도 낮게 나오나요?','3년을 서로 비교해도 되나요?','차이가 작은 다른 질문은요?','왜 올랐나요?','가중치를 안 쓰면요?','인종은요?','극단적인 두 곳만 고른 것 아닌가요?','만족이 해마다 떨어졌다는 뜻인가요?'}
n=0
for x in json.loads((B/'발표질문.json').read_text()):
    if x['q'] in skip or re.sub(r'\W','',x['q']) in have: continue
    out.append(dict(q=[x['q']],a=x['a'],id='',screen=x['screen']));n+=1
extra=B/'추가질문.json'
if extra.exists():
    for k,qs in json.loads(extra.read_text()).items():
        m=[x for x in out if x['a']==k]
        if m: m[0]['m']=[q for q in qs if q not in m[0]['q']]
ez=dict(l.split(' => ',1) for l in (B/'원고'/'05_쉬운설명.md').read_text().splitlines() if ' => ' in l)
for x in out: x['e']=ez.get(x['q'][0],'')
miss=[x['q'][0] for x in out if not x['e']]
if miss: print('쉬운 설명이 없는 답',miss)
(B/'짧은답.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')));print('짧은 답',len(out),'질문 말투',sum(len(x['q'])+len(x.get('m',[])) for x in out),'발표에서 가져온 것',n)
