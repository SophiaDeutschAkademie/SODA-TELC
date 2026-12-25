"""Koreanische Wortformen der Entwürfe, die in keiner Seite der Repositories vorkommen (Tippfehler finden):
python3 neu.py ENTWURFSORDNER N … [-r REPO …]   (-r: weitere Repositories, z. B. SODA-Lehrwerk, für einen größeren Vergleichswortschatz)"""
import collections, os, re, sys
APP = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))  # Ordner telc-b2
A=sys.argv[1:]; REPO=[os.path.dirname(APP)]
if '-r' in A: k=A.index('-r'); REPO+=A[k+1:]; A=A[:k]
if len(A)<2: sys.exit(__doc__)
DSL,N=A[0],A[1:]; EIGEN=re.compile(r'erk(%s)_|Modelltest (%s) 해설'%('|'.join(N),'|'.join(N)))
W=collections.Counter()
for r in REPO:
    for d,_,fs in os.walk(r):
        if '/.git' in d: continue
        for f in fs:
            p=os.path.join(d,f)
            if not re.search(r'\.(html|js|json|py|md|txt)$',f) or ('telc-b2' in d and EIGEN.search(f)) or os.path.getsize(p)>60_000_000: continue
            W.update(re.findall(r'[가-힣]+',open(p,encoding='utf-8',errors='ignore').read()))
ende,anfang,neu=collections.Counter(),collections.Counter(),{}
for w in W:
    for k in (1,2,3): ende[w[-k:]]+=len(w)>k+1
    for k in range(2,len(w)+1): anfang[w[:k]]+=1
def bekannt(w):
    for k in (1,2,3,4):
        if len(w)-k<2: return False
        s,e=w[:-k],w[-k:]
        if s in W and W[s]>=2 and (ende[e]>=30 or k==4) or anfang[s]>=3 and ende[e]>=30: return True
for n in N:
    t=open(f'{DSL}/{n}.txt',encoding='utf-8').read()
    for m in re.finditer(r'[가-힣]+',t):
        if m[0] not in W and not bekannt(m[0]): neu.setdefault(m[0],(n,t[max(0,m.start()-14):m.end()+14].replace('\n','⏎')))
print(len(neu),'zu lesen'); print('\n'.join(f'{w} | {n} {z}' for w,(n,z) in sorted(neu.items())))
