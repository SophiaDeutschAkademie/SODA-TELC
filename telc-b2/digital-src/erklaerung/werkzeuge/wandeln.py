"""Entwurf -> erkN_lesen.py, erkN_hoeren.py (telc B2): python3 wandeln.py ENTWURFSORDNER N [l] [-o ZIELORDNER]
l: nur Lesen und Sprachbausteine. Der Entwurf heißt N.txt; Aufbau: README.md in diesem Ordner. Zitate dürfen mit ~~ abgekürzt sein (Anfang ~~ Ende)."""
import json, os, re, sys
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
A_=sys.argv[1:]; ZIEL=f'{APP}/digital-src/erklaerung'
if '-o' in A_: k_=A_.index('-o'); ZIEL=A_[k_+1]; del A_[k_:k_+2]
if len(A_)<2: sys.exit(__doc__)
DSL=A_[0]
q=lambda s: json.dumps(s,ensure_ascii=False)
FEST_P=['Über Erfahrungen sprechen','Diskussion','Gemeinsam etwas planen']
HEAD='약 15분, 두 사람(또는 세 사람)이 함께'
NOTE='말하기 모범 예시는 PDF 23쪽에 있습니다. 시험 첫머리의 서로 소개(Einander kennenlernen)는 채점하지 않습니다. 각 Teil은 표현력, 과제 수행, 형식적 정확성, 발음·억양으로 25점씩 평가합니다.'
P1TASK='고정 주제 7개(읽은 책, 본 영화, 다녀온 여행, 가 본 음악 공연, 가 본 스포츠 경기, 삶에서 중요했던 사람, 중요한 경험) 중 하나를 골라 약 1분 30초 동안 경험을 이야기합니다. 그다음 파트너의 질문에 답합니다. 파트너가 말할 때는 끊지 말고 잘 들은 뒤 질문합니다. Teil 1은 집에서 미리 준비해 옵니다.'
CRIT=[['I','Behandlung des Schreibanlasses','고른 Leitpunkt 3개(또는 2개와 eigener Aspekt)를 상황에 맞게 다뤘는지 봅니다. 포인트마다 세부 사항과 구체적인 질문이나 요구가 있어야 합니다.'],['II','Kommunikative Gestaltung','Betreff·Anrede·Einleitung·Schluss·Gruß를 갖추고 Sie로 썼는지, 문단을 나눴는지, 공손한 접속법 2식과 연결어로 문장을 이었는지 봅니다.'],['III','Formale Richtigkeit','문장 구조, 어형 변화, 철자의 오류가 이해를 방해하지 않는지 봅니다.']]
WINTRO='Aufgabe A(정보 요청)와 B(항의) 중 하나만 골라 30분 안에 최소 150단어로 씁니다. 두 과제 모두 a) Leitpunkt 4개 중 3개, 또는 b) 2개와 내가 고른 다른 내용(eigener Aspekt) 1개를 다룹니다. 처음 3분 안에 포인트 3개에 쓸 내용이 바로 떠오르는 과제를 고르고, 쓰는 도중에 바꾸지 마십시오. 두 과제 모두 회사에 보내는 이메일이므로 Sie로 씁니다.'
CNOTE='세 기준을 각각 A·B·C·D(5·3·1·0점)로 평가하고 합계 15점에 3을 곱해 최대 45점입니다. 기준 I이 D이면 그 기준은 0점이므로, 포인트를 빠뜨리거나 과제와 다른 내용을 쓰지 마십시오.'
def zitat(roh,texte,wo):
    roh=roh.strip()
    if '~~' in roh:
        a,b=(x.strip() for x in roh.split('~~')); F=[]
        for t in texte:
            i=t.find(a)
            while i>=0:
                j=t.find(b,i+len(a)-1)
                if j>=0: F.append(t[i:j+len(b)])
                i=t.find(a,i+1)
        F=sorted(set(F),key=len)
        if not F: sys.exit(f'{wo}: Bereich nicht gefunden: {roh[:120]}')
        z=F[0]
    else:
        if not any(roh in t for t in texte): sys.exit(f'{wo}: Zitat nicht in der Vorlage: {roh[:150]}')
        z=roh
    if '{{' in z: sys.exit(f'{wo}: Lücke im Zitat: {z[:120]}')
    if len(z)>420: print(f'  Hinweis {wo}: langes Zitat ({len(z)}): {z[:80]} …')
    return z
def lesen(pfad):
    A=[]
    for nr,z in enumerate(open(pfad,encoding='utf-8'),1):
        z=z.rstrip('\n').strip()
        if not z or z.startswith('#'): continue
        if z.startswith('@'): k,_,r=z[1:].partition(' '); A.append((k,r.strip(),[])); continue
        m=re.match(r'\[(\d+) (\w)(?: (.+))?\]$',z)
        if m: A[-1][2].append(('item',(m[1],m[2],m[3]))); continue
        m=re.match(r'(-[abc]|[A-Za-z]+): ?(.*)$',z)
        if not m: sys.exit(f'{pfad}:{nr}: Zeile nicht verstanden: {z[:100]}')
        A[-1][2].append((m[1],m[2].strip()))
    return A
def paar(s,wo,t=' = '):
    if t not in s: sys.exit(f'{wo}: „{t.strip()}“ fehlt: {s[:100]}')
    a,b=s.split(t,1); return [a.strip(),b.strip()]
def teile(kv,texte,ant,wo):
    kopf,I={},[]
    for k,v in kv:
        if k=='item':
            if ant.get(v[0])!=v[1]: sys.exit(f'{wo} {v[0]}: Antwort {v[1]}, Vorlage {ant.get(v[0])}')
            I.append({'no':v[0],'ans':v[1],'form':v[2],'basis':[]})
        elif not I: kopf[k]=v
        else:
            i=I[-1]; w=f"{wo} {i['no']}"
            if k=='q': a,b=paar(v,w,' => '); i['basis'].append([zitat(a,texte(i['no']),w),b])
            elif k[0]=='-': i.setdefault('wrong',{})[k[1]]=v
            elif k=='v': i['vocab']=[paar(x,w) for x in v.split(' | ')]
            elif k in i: sys.exit(f'{w}: {k} doppelt')
            else: i[k]=v
    if [i['no'] for i in I]!=list(ant): sys.exit(f"{wo}: Nummern {[i['no'] for i in I]} statt {list(ant)}")
    return kopf,I
def z_item(i,felder,e='    '):
    Z=[f'{e}{{"no": {q(i["no"])}, "ans": {q(i["ans"])},']; f=e+' '
    for aus,k,pflicht in felder:
        if k=='basis':
            if not i['basis']: sys.exit(f"Nr. {i['no']}: ohne Zitat")
            Z.append(f'{f}"basis": ['+(',\n'+f+'          ').join('['+', '.join(q(x) for x in b)+']' for b in i['basis'])+'],'); continue
        if k=='wrong': Z.append(f'{f}"wrong": {{'+(',\n'+f+'          ').join(f'{q(a)}: {q(b)}' for a,b in sorted(i['wrong'].items()))+'},'); continue
        if k=='vocab':
            if not 3<=len(i.get('vocab',[]))<=4: sys.exit(f"Nr. {i['no']}: vocab {len(i.get('vocab',[]))}")
            Z.append(f'{f}"vocab": ['+', '.join(f'[{q(a)}, {q(b)}]' for a,b in i['vocab'])+'],'); continue
        if k in i: Z.append(f'{f}{q(aus)}: {q(i[k])},')
        elif pflicht is True: sys.exit(f"Nr. {i['no']}: {k} fehlt")
        elif pflicht=='': Z.append(f'{f}{q(aus)}: "",')
    Z[-1]=Z[-1][:-1]+'},'; return '\n'.join(Z)
def liste(L,e): return ',\n'.join(f'{e}{q(x)}' if isinstance(x,str) else f'{e}[{", ".join(q(y) for y in x)}]' for x in L)
def satz(P,no,loes,roh,wo):
    """Satz mit gefüllten Lücken; roh: None (ganzer Satz) oder Ausschnitt (auch Anfang ~~ Ende)"""
    p=next(x for x in P if f'{{{{{no}}}}}' in x); M='\u0001'; t=re.sub(r'\{\{(\d+)\}\}',lambda m:(M if m[1]==no else '')+loes[m[1]],p); i=t.index(M); t=t.replace(M,'')
    G=[0]+[m.end() for m in re.finditer(r'(?<!\d)(?<!\bbzw)(?<!\bca)(?<!z\. B)(?<!\bSt)[.!?:][“)]?\s+(?=[„(]?[A-ZÄÖÜ0-9])',t)]+[len(t)]; a=max(g for g in G if g<=i); b=min(g for g in G if g>i); s=t[a:b].strip()
    if not roh: return s
    z=zitat(roh.replace('…','').strip(),[t],wo); k=t.find(z)
    if not k<=i<k+len(z): sys.exit(f'{wo}: Ausschnitt ohne die Lücke: {z[:80]}')
    vor='' if k==0 or k in G or re.search(r'[.!?:][“)]?\s$',t[:k]) else '… '; nach='' if re.search(r'[.!?:][“)]?$',z) or k+len(z)==len(t) else ' …'; return vor+z+nach
def bau(N,nurlesen=False):
    D=json.load(open(f'{APP}/digital-src/data/mt{N}.json',encoding='utf-8')); L,H,S=D['lesen'],D['hoeren'],D['schreiben']; HT=json.load(open(f'{APP}/digital-src/audio-src/hoertexte-{N}.json',encoding='utf-8')); A={}
    for k,r,kv in lesen(f'{DSL}/{N}.txt'):
        if k in A: sys.exit(f'Abschnitt {k} doppelt')
        A[k]=(r,kv)
    ant=lambda t: {i['no']: i['answer'] for i in t['items']}; pt=lambda x:(x.get('text') or x.get('h') or '') if isinstance(x,dict) else x; kopf=lambda k,F: [f'  "{a}": {q(k[a])},' for a in F]
    aus=[f'# telc B2 Modelltest {N} — Leseverstehen 1–20, Sprachbausteine 21–40 해설 (형식: FORMAT.md)','']
    T={x['no']:[pt(p) for p in x['paragraphs']] for x in L['t1']['texts']}; k,I=teile(A['L1'][1],lambda n:T[n],ant(L['t1']),'L1'); aus+=['LESEN1 = {',*kopf(k,['tip']),'  "items": [',*[z_item(i,[('topic','o',True),('basis','basis',True),('why','w',True),('trap','t',''),('vocab','vocab',True)]) for i in I],'  ],','}','']
    T2=[pt(p) for p in L['t2']['paragraphs']]+[L['t2'].get('lead','')]; k,I=teile(A['L2'][1],lambda n:T2,ant(L['t2']),'L2')
    for i in I:
        if set(i.get('wrong',{}))!=set('abc')-{i['ans']}: sys.exit(f"L2 {i['no']}: Optionen {sorted(i.get('wrong',{}))}")
    aus+=['LESEN2 = {',*kopf(k,['intro','tip']),'  "items": [',*[z_item(i,[('basis','basis',True),('why','w',True),('wrong','wrong',True),('vocab','vocab',True)]) for i in I],'  ],','}','']
    IT={a['letter']:[v for v in (a.get('header'),a.get('tag'),a['title'],a.get('subtitle'),*(a.get('facts') or []),*(a.get('body') or []),a.get('footer')) if v] for a in L['t3']['infos']}; alle=[v for x in IT.values() for v in x]; an3=ant(L['t3']); k,I=teile(A['L3'][1],lambda n: IT[an3[n]] if an3[n] in IT else alle,an3,'L3'); aus+=['LESEN3 = {',*kopf(k,['tip']),'  "items": [',*[z_item(i,[('cond','c',True),('basis','basis',True),('why','w',True),('trap','t','')]) for i in I],'  ],','}','']
    x=L['sb1']; LO={i['no']:i['options'][i['answer']] for i in x['items']}; r,kv=A['SB1']; k,I=teile(kv,lambda n:[],ant(x),'SB1')
    for i in I:
        if set(i.get('wrong',{}))!=set('abc')-{i['ans']}: sys.exit(f"SB1 {i['no']}: Optionen {sorted(i.get('wrong',{}))}")
        i['sent']=satz(x['paragraphs'],i['no'],LO,i.pop('s',None),f"SB1 {i['no']}")
    aus+=['SB1 = {',f'  "title": {q(r)},',*kopf(k,['tip']),'  "items": [',*[z_item(i,[('sent','sent',True),('ko','k',True),('why','w',True),('wrong','wrong',True)]) for i in I],'  ],','}','']
    x=L['sb2']; r,kv=A['SB2']; k,I=teile(kv,lambda n:[],ant(x),'SB2'); LO={i['no']:i['form'] for i in I}
    for i in I:
        if not i['form'] or i['form'].upper().replace('SS','ß').lower()!=x['words'][i['ans']].replace('SS','ß').lower(): sys.exit(f"SB2 {i['no']}: Form {i['form']} / {x['words'][i['ans']]}")
    for i in I: i['sent']=satz(x['paragraphs'],i['no'],LO,i.pop('s',None),f"SB2 {i['no']}")
    aus+=['SB2 = {',f'  "title": {q(x["title"])},',*kopf(k,['tip','unused']),'  "items": [',*[z_item(i,[('sent','sent',True),('ko','k',True),('why','w',True),('wrong','x','')]) for i in I],'  ],','}','']
    open(f'{ZIEL}/erk{N}_lesen.py','w',encoding='utf-8').write('\n'.join(aus)); print(N,'Lesen geschrieben',os.path.getsize(f'{ZIEL}/erk{N}_lesen.py'))
    if nurlesen: return
    aus=[f'# telc B2 Modelltest {N} — Hörverstehen 41–60, Schriftlicher und Mündlicher Ausdruck 해설 (형식: FORMAT.md)','']
    HX={'1':{x['no']:[x['text']] for x in HT['teil1']},'2':[u['text'] for u in (HT['teil2'] if isinstance(HT['teil2'],list) else HT['teil2']['turns'])],'3':{x['no']:[x['text']]+([x['situation']] if x.get('situation') else []) for x in HT['teil3']}}
    for t,ti in (('1','뉴스(Nachrichtensendung)'),('2','라디오 인터뷰'),('3','안내 방송')):
        hx=HX[t]; r,kv=A['H'+t]; k,I=teile(kv,(lambda n,hx=hx:hx) if t=='2' else (lambda n,hx=hx:hx[n]),ant(H['t'+t]),'H'+t); ST={i['no']:i['text'] for i in H['t'+t]['items']}
        for i in I: i['st']=ST[i['no']]
        aus+=[f'HOEREN{t} = {{',f'  "title": {q(r or ti)},',*kopf(k,['intro','tip']),'  "items": [',*[z_item(i,[('st','st',True),('stko','s',True),('basis','basis',True),('why','w',True)]) for i in I],'  ],','}','']
    g=lambda kv,s:[v for k,v in kv if k==s]; aus+=['SCHREIBEN = {',f'  "intro": {q(WINTRO)},','  "tasks": [']
    for t in S['tasks']:
        r,kv=A['W'+t['letter']]; wo='W'+t['letter']; pts=t['points']; P=[paar(v,wo,' | ') for v in g(kv,'p')]; n=len(t['model']['text'].split('\n\n'))
        if len(P)!=len(pts): sys.exit(f'{wo}: Punkte {len(P)}/{len(pts)}')
        if len(g(kv,'m'))!=n: sys.exit(f'{wo}: Absätze {len(g(kv,"m"))}/{n}')
        aus+=[f'    {{"letter": {q(t["letter"])}, "title": {q(r)},',f'     "situation": {q(g(kv,"sit")[0])},','     "points": [',liste([[a,*b] for a,b in zip(pts,P)],'       ')+'],','     "traps": [',liste(g(kv,'x'),'       ')+'],','     "structure": [',liste([paar(v,wo) for v in g(kv,'b')],'       ')+'],','     "model_ko": [',liste(g(kv,'m'),'       ')+'],','     "redemittel": [',liste([paar(v,wo) for v in g(kv,'r')],'       ')+']},']
    aus+=['  ],','  "criteria": [',liste(CRIT,'    ')+'],',f'  "criteria_note": {q(CNOTE)},','}','']
    aus+=['SPRECHEN = {',f'  "names": [{", ".join(q(x) for x in FEST_P)}],',f'  "head": {q(HEAD)},',f'  "note": {q(NOTE)},']
    for t in '123':
        r,kv=A['P'+t]; wo='P'+t; aus+=[f'  "t{t}": {{',f'    "task": {q(P1TASK if t=="1" else g(kv,"task")[0])},']
        if t=='2': aus+=['    "a_label": "글의 찬성 논거",',f'    "a": {q(g(kv,"a")[0])},',f'    "b_label": {q((g(kv,"bl") or ["글의 반대 논거와 중간 해법"])[0])},',f'    "b": {q(g(kv,"b")[0])},','    "steps": [',liste([paar(v,wo) for v in g(kv,'s')],'      ')+'],']
        aus+=['    "points": [',liste(g(kv,'x'),'      ')+'],','    "redemittel": [',liste([paar(v,wo) for v in g(kv,'r')],'      ')+'],','  },']
    aus+=['}','']; open(f'{ZIEL}/erk{N}_hoeren.py','w',encoding='utf-8').write('\n'.join(aus)); print(N,'Hören geschrieben',os.path.getsize(f'{ZIEL}/erk{N}_hoeren.py'))
if __name__=='__main__': bau(int(A_[1]),'l' in A_[2:])
