"""Abweichungen aus pruefen.py noch einmal mit anderen Ausschnitten mitlesen: python3 nachhoeren.py 9 [10 …]   (im Arbeitsordner mit roh/)

Der Erkenner verhört sich an Stückgrenzen. Gemeldet wird nur, was auch in drei anderen Ausschnitten nicht so gelesen wird, wie es im Text steht.
"""
import difflib, os, re, sys
from hoer import erkenne_viele, gleich, lautschrift, lies_mit, norm, segmente, wav16

S = segmente()


def pruefe(k):
    f = f'roh/{k}.mp3'; A = norm(S[k]['t']); G = lies_mit(f)[1]; B = [(w, g[1], g[2]) for g in G for w in norm(g[0])]; J = []
    for op, i, j, u, v in difflib.SequenceMatcher(None, A, [b[0] for b in B], autojunk=False).get_opcodes():
        if op == 'equal' or gleich(A[i:j], [b[0] for b in B[u:v]]): continue
        a = B[max(0, u - 1)][1]; b = B[min(len(B) - 1, v)][2]; J.append((A[max(0, i - 1):j + 1], ' '.join(A[i:j]), ' '.join(x[0] for x in B[u:v]), a, b))
    if not J: return []
    V = []
    for n, (_, _, _, a, b) in enumerate(J):
        for m, (p, q) in enumerate(((3.0, 3.0), (6.5, 1.5), (1.2, 6.0))): V.append(wav16(f, f'/tmp/nh{os.getpid()}-{n}-{m}.wav', a - p, b + q))
    E = erkenne_viele(V); R = []
    for n, (soll, w, ist, a, b) in enumerate(J):
        T = [' '.join(map(lautschrift, norm(E[3 * n + m]['text']))) for m in range(3)]
        if not any(' '.join(map(lautschrift, soll)) in t for t in T): R.append((round(a, 1), w or '–', ist or '–', [re.sub(r'\s+', ' ', E[3 * n + m]['text']) for m in range(3)]))
    for v in V: os.remove(v)
    return R


if __name__ == '__main__':
    for k in [k for k in S if any(re.match(a + r'(?!\d)', k) for a in sys.argv[1:]) and os.path.exists(f'roh/{k}.mp3')]:
        for t, soll, ist, T in pruefe(k): print(f'{k} {t} s: „{soll}“ gehört als „{ist}“\n     ' + '\n     '.join(T), flush=True)
