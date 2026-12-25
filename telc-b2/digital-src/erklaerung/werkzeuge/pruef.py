"""Mechanische Gegenproben für die telc-B2-Erklärungen: python3 pruef.py N …   (-v: auch Formen zeigen, die nicht wörtlich im Test stehen)
Zahlen, Verneinung, Partikeln, Klammern, Ort und Wortlaut der deutschen Zitate, Überschriften mit Buchstaben, R/F"""
import importlib.util, json, os, re, subprocess, sys
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
B=APP+'/digital-src/erklaerung'
def lade(f):
    s=importlib.util.spec_from_file_location(f,f'{B}/{f}.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ZW={"zwei":2,"drei":3,"vier":4,"fünf":5,"sechs":6,"sieben":7,"acht":8,"neun":9,"zehn":10,"elf":11,"zwölf":12,"dreizehn":13,"vierzehn":14,"fünfzehn":15,"sechzehn":16,"siebzehn":17,"achtzehn":18,"neunzehn":19,"zwanzig":20,"dreißig":30,"vierzig":40,"fünfzig":50,"sechzig":60,"siebzig":70,"achtzig":80,"neunzig":90,"hundert":100,"tausend":1000}
KO={1:["하나","한 ","첫"],2:["둘","두 ","이틀","양쪽","두세","쌍","이번 주"],3:["셋","세 ","사흘","석"],4:["넷","네 ","나흘"],5:["다섯","닷새"],6:["여섯","엿새"],7:["일곱","이레"],8:["여덟"],9:["아홉"],10:["열"],11:["열한"],12:["열두"],13:["열세"],14:["열네","2주"],15:["열다섯","보름"],16:["열여섯"],17:["열일곱"],18:["열여덟"],19:["열아홉"],20:["스무","스물"],30:["서른"],40:["마흔"],50:["쉰","절반"],60:["예순"],70:["일흔"],80:["여든"],90:["아흔"]}
def art(w):
    w=w.lower()
    if len(w)==1: return 'k' if w in 'lmnr' else 'v'
    if re.search(r'(n|m|l|ng)$',w): return 'k'
    if re.search(r'(k|ck|p|g|b)$',w): return '?'
    return 'v'
PAAR={'은':'은는','는':'은는','이':'이가','가':'이가','을':'을를','를':'을를','과':'과와','와':'과와'}
P1=re.compile(r"(?<![\(A-Za-zÄÖÜäöüß])([A-Za-zÄÖÜäöüßéèç’'\-]*[A-Za-zÄÖÜäöüßéç])([“”…!\?\.’]*)(\([^()]*?\))?(은|는|이|가|을|를|과|와|으로|로)(?=[ ,\.\)\?!:;“”’]|$)")
P2=re.compile(r"([가-힣])(’?)(\([^()]*?\))(은|는|이|가|을|를|과|와|으로|로)(?=[ ,\.\)\?!:;“”’]|$)")
norm=lambda t: re.sub(r'\s+',' ',t.replace('\u00ad','').replace('’',"'")).strip()
W=lambda t: re.findall(r'[a-zäöüßé]+',t.lower())
FUELL=set('sich etwas jemand jemanden jemandem der die das den dem des ein eine einen einem einer eines sein werden zu und oder mit von auf an in für es nicht'.split())
def alles(o): return ' '.join(alles(v) for v in (o.values() if isinstance(o,dict) else o)) if isinstance(o,(dict,list,tuple)) else str(o)
def drin(g,txt):
    txt=norm(txt).lower(); pos=0
    for st in [x.strip(' ,.;:!?') for x in re.split(r'…|\.\.\.| / ',norm(g)) if x.strip(' ,.;:!?')]:
        k=txt.find(st.lower(),pos)
        if k<0: return False
        pos=k+1
    return True
VERB='-v' in sys.argv
for n in [int(x) for x in sys.argv[1:] if x.isdigit()]:
    L,H=lade(f'erk{n}_lesen'),lade(f'erk{n}_hoeren'); D=json.load(open(f'{APP}/digital-src/data/mt{n}.json',encoding='utf-8')); HT=json.load(open(f'{APP}/digital-src/audio-src/hoertexte-{n}.json',encoding='utf-8')); out=[]
    pdf=subprocess.run(['pdftotext','-f','17','-l','23',f'{APP}/telc B2 Modelltest {n}.pdf','-'],capture_output=True,text=True).stdout; pdf=re.sub(r'(?<=[a-zäöüß])-\n(?=[a-zäöüß])','',pdf)
    pdf2=subprocess.run(['pdftotext','-layout','-f','17','-l','23',f'{APP}/telc B2 Modelltest {n}.pdf','-'],capture_output=True,text=True).stdout; pdf2=re.sub(r'(?<=[a-zäöüß])-\s*\n\s*(?=[a-zäöüß])','',pdf2)
    ohne={k:D[k] for k in ('lesen','hoeren','schreiben')}; fuell=lambda q: ' '.join(re.sub(r'\{\{(\d+)\}\}',lambda m:LO[m[1]],p) for p in D['lesen'][q]['paragraphs'])
    LO={i['no']:i['options'][i['answer']] for i in D['lesen']['sb1']['items']}; LO.update({i['no']:D['lesen']['sb2']['words'][i['answer']].lower() for i in D['lesen']['sb2']['items']})
    ganz=alles(ohne)+' '+alles(HT)+' '+pdf+' '+pdf2+' '+fuell('sb1')+' '+fuell('sb2'); korp=set(W(ganz))
    UE={h['letter']:h['text'] for h in D['lesen']['t1']['headlines']}; T1={x['no']:alles(x['paragraphs']) for x in D['lesen']['t1']['texts']}; IT={a['letter']:alles(a) for a in D['lesen']['t3']['infos']}; HX={x['no']:x['text'] for q in ('teil1','teil3') for x in HT[q]}; h2=alles(HT['teil2'])
    teile=[('L1',L.LESEN1),('L2',L.LESEN2),('L3',L.LESEN3),('S1',L.SB1),('S2',L.SB2),('H1',H.HOEREN1),('H2',H.HOEREN2),('H3',H.HOEREN3)]
    for t,o in teile:
        for i in o['items']:
            no,ans=i['no'],i['ans']; w=i['why']
            for de,ko in i.get('basis',[]):
                kt=ko.replace(',','')
                for z in {int(re.sub(r'[.\u202f\u00a0 ]','',x)) for x in re.findall(r'\d+(?:[.\u202f\u00a0 ]\d{3})*',de)}:
                    if str(z) not in kt and not any(k in kt for k in KO.get(z,[])) and not (z>=10000 and f'{z//10000}만' in kt): out.append(f'{t} {no}: Zahl {z} fehlt: {ko[:80]}')
                for wort,z in ZW.items():
                    if re.search(rf'\b{wort}\b',de,re.I) and str(z) not in kt and not any(k in kt for k in KO.get(z,[])) and not (z==100 and '백' in kt) and not (z==1000 and '천' in kt): out.append(f'{t} {no}: Zahlwort {wort} fehlt: {ko[:80]}')
                nd=re.findall(r'\b(nicht|kein\w*|nie|niemals|niemand\w*|nichts|weder|nirgends|keinesfalls|keineswegs|ohne)\b',de); nk=re.findall(r'않|(?<![가-힣])안 |못|(?<!관계)없|아니|아닌|아닙|말고|마십시오|말라|모자라|금지|모르',ko)
                if nd and not nk: out.append(f'{t} {no}: Verneinung? DE „{de[:90]}“ KO {ko[:90]}')
                if nk and not nd and not re.search(r'\b(kaum|statt|un\w+|leer\w*|verboten|erst|nur|bloß|lediglich|ausschließlich|wenig\w*|vergeblich|sonst|höchstens|geschlossen|fehl\w+|\w*los\w*|selten\w*|verlo\w+|versag\w*|mangel\w*|gering\w*)\b',de,re.I): out.append(f'{t} {no}: KO verneint, DE nicht? DE „{de[:90]}“ KO {ko[:90]}')
            if t[0]=='H':
                neg=bool(re.search(r'틀립니다|틀리|반대|아닙니다|다릅니다|맞지 않|없습니다|않습니다|어긋|아니라|바로잡',w))
                if ans=='F' and not neg: out.append(f'{t} {no}: F, aber kein verneinendes Wort: {w[:90]}')
                if ans=='R' and re.search(r'문장이 틀립|이 틀립니다|가 틀립니다',w): out.append(f'{t} {no}: R, aber „틀립니다“')
            if t=='L1':
                if f'제목 {ans}' not in w: out.append(f'L1 {no}: 제목 {ans} fehlt in why')
                for m in re.finditer(r'(?<![A-Za-z])([a-j]) „([^“]+)“',i.get('trap') or ''):
                    if UE.get(m[1])!=m[2]: out.append(f'L1 {no}: Überschrift {m[1]} heißt „{UE.get(m[1])}“, nicht „{m[2]}“')
            if t=='L2' and f'보기 {ans}' not in w: out.append(f'L2 {no}: 보기 {ans} fehlt in why')
            for feld,txt in [('w',w),('t',i.get('trap') or '')]+([(k,v) for k,v in i['wrong'].items()] if isinstance(i.get('wrong'),dict) else [('x',i.get('wrong') or '')]):
                for g in re.findall(r'„([^“]+)“',txt):
                    ort={'L1':T1.get(no,'')+' '+' '.join(UE.values()),'H1':HX.get(no,'')+' '+i.get('st',''),'H3':HX.get(no,'')+' '+i.get('st',''),'H2':h2+' '+i.get('st','')}.get(t,ganz)
                    if not drin(g,ort): out.append(f'{t} {no} {feld}: „{g}“ steht {"woanders" if drin(g,ganz) else "NIRGENDS"}')
                if t[0]!='S':
                    for g in re.findall(r'(?<![„A-Za-zÄÖÜäöüß])([A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß0-9… ,\.\-]*[A-Za-zÄÖÜäöüß0-9])\([^()A-Za-z]*[가-힣][^()]*\)',txt):
                        f=[x for x in W(g) if len(x)>3 and x not in korp and x not in FUELL and not any(k.startswith(x[:max(4,len(x)-3)]) for k in korp)]
                        if f: out.append(f'{t} {no} {feld}: „{g}“ – nicht im Test: {" ".join(f)}')
                        elif VERB and not drin(g,ganz): out.append(f'{t} {no} {feld}: „{g}“ nicht wörtlich')
    txte=[]
    def sammeln(o,wo):
        if isinstance(o,dict):
            for k,v in o.items(): sammeln(v,f'{wo}.{k}')
        elif isinstance(o,(list,tuple)):
            for k,v in enumerate(o): sammeln(v,f'{wo}[{k}]')
        elif isinstance(o,str) and re.search('[가-힣]',o): txte.append((wo,o))
    for nm,o in teile+[('W',H.SCHREIBEN),('P',H.SPRECHEN)]: sammeln(o,nm)
    for wo,z in txte:
        if wo[0] in 'WP' and '.points' in wo or '.traps' in wo or '.steps' in wo:
            for g in re.findall(r'„([^“]+)“',z):
                if not drin(g,ganz) and not re.search(r'처럼|같은',z[z.find(g):z.find(g)+len(g)+12]): out.append(f'{wo}: „{g[:90]}“ steht NIRGENDS')
        for m in P1.finditer(z):
            w,_,kl,p=m.groups(); vor=z[:m.start(1)]
            if vor.count('(')>vor.count(')'): continue
            a=art(w)
            if a=='?': continue
            soll=('로' if a=='v' or w.endswith('l') else '으로') if p in ('으로','로') else PAAR[p][0 if a=='k' else 1]
            if soll!=p: out.append(f'Partikel {wo}: {z[max(0,m.start()-20):m.end()+6].strip()} -> {soll}')
        for m in P2.finditer(z):
            s,_,kl,p=m.groups(); c=(ord(s)-0xAC00)%28; soll=('로' if c in (0,8) else '으로') if p in ('으로','로') else PAAR[p][0 if c else 1]
            if soll!=p: out.append(f'Partikel {wo}: {z[max(0,m.start()-20):m.end()+6].strip()} -> {soll}')
        if '  ' in z: out.append(f'Leerzeichen {wo}: {z[:60]}')
        if re.search(r'(니다|십시오)$',z) and '.basis' not in wo and '.structure' not in wo: out.append(f'Punkt fehlt {wo}: …{z[-40:]}')
        if re.search(r'(니다|습니까)\.\.|,,|\.,',z): out.append(f'Satzzeichen {wo}: {z[:60]}')
        if z.count('‘')!=z.count('’') or z.count('„')!=z.count('“') or len(re.findall(r'\(',z))!=len(re.findall(r'(?<![a-c])\)|(?<=[A-Za-zÄÖÜäöüß]{2})\)|(?<=[ (][a-c])\)(?=[가-힣])',re.sub(r'(?<![A-Za-z(])[ab]\)','',z))): out.append(f'Klammern {wo}: {z[:80]}')
        if re.search(r'(?<!니)다\. |(?<!니)다\.$',z) and not re.search(r'습니다|입니다|니다',z): out.append(f'해라체? {wo}: {z[:80]}')
    print(f'== {n}: {len(out)}'); print('\n'.join('  '+x for x in out))
