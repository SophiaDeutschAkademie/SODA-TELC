"""Anfang und Ende jeder Stelle in den fertigen Dateien mitlesen: python3 raender.py 9.1 …   Gemeldet wird, wenn die ersten oder letzten drei Wörter nicht am Rand zu hören sind."""
import json, os, sys, time
from hoer import erkenne_viele, lautschrift, norm, segmente, teiltexte, wav16
TEXT = {k: t for s in segmente().values() for k, t in teiltexte(s)}
laut = lambda W: ''.join(map(lautschrift, W))
t0 = time.time(); J = []
for a in sys.argv[1:]:
    N, t = a.split('.')
    for k, p, q in json.load(open(f'fertig/zeiten{N}.json'))[t]:
        if k in TEXT:
            W = norm(TEXT[k])
            if q - p < 11: J.append((a, k, 'ganz', p - 0.15, q + 0.15, W))
            else: J += [(a, k, 'Anfang', p - 0.15, p + 4.5, W), (a, k, 'Ende', q - 4.5, q + 0.15, W)]
def lesen(J):
    V = [wav16(f'fertig/telc C1 HS Modelltest {a}.mp3', f'/tmp/ra{os.getpid()}-{i}.wav', p, q) for i, (a, k, r, p, q, W) in enumerate(J)]; E = [norm(e['text']) for e in erkenne_viele(V)]
    for v in V: os.remove(v)
    return E
def gut(r, W, H):
    n = min(3, len(W)); A, B = laut(W[:n]), laut(W[-n:]); h = laut(H)
    return (r == 'Ende' or h.startswith(A) or A in laut(H[:n + 2])) and (r == 'Anfang' or h.endswith(B) or B in laut(H[-n - 2:]))
S = [(j, e) for j, e in zip(J, lesen(J)) if not gut(j[2], j[5], e)]
if S:   # zweiter Blick mit anderem Ausschnitt
    J2 = [(a, k, r, p, (q + 3 if r == 'Anfang' else q), W) if r != 'Ende' else (a, k, r, p - 3, q, W) for (a, k, r, p, q, W), _ in S]; S = [(j, e, f) for (j, e), f in zip(S, lesen(J2)) if not gut(j[2], j[5], f)]
for (a, k, r, p, q, W), e, f in S: print(f'{a} {k} {r} bei {p:.1f}: Text „{" ".join(W[:5] if r == "Anfang" else W[-5:])}“  gehört „{" ".join(e[:7] if r == "Anfang" else e[-7:])}“ / „{" ".join(f[:7] if r == "Anfang" else f[-7:])}“')
print(len(J), 'Ränder gelesen,', len(S), 'zu prüfen,', round(time.time() - t0), 's', flush=True)
