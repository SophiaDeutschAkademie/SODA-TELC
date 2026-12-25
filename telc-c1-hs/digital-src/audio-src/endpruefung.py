"""Fertige MP3 Stelle für Stelle prüfen: python3 endpruefung.py 9.1 9.2 9.3 …   (im Arbeitsordner mit fertig/)

Liest jede Stelle mit dem Erkenner mit und vergleicht sie mit dem Text, misst Lautheit und Tempo jeder Stelle und ob die Pausen leer und lang genug sind.
Abweichungen werden in anderen Ausschnitten noch einmal mitgelesen; gemeldet wird nur, was auch dort anders klingt.
"""
import difflib, json, os, sys
import numpy as np
from hoer import SR, erkenne_viele, gleich, lautschrift, lies, lufs, norm, rahmen, segmente, silben, stille, teiltexte, wav16

TEXT = {k: t for s in segmente().values() for k, t in teiltexte(s)}


def mitlesen(f, Z, hoechstens=40):
    """{Stelle: gehörter Text}; lange Stellen werden an einer Pause geteilt"""
    x = lies(f); e, _ = rahmen(x); P = [(a + b) / 2 for a, b in stille(e, np.percentile(e[e > -60], 95) - 34, 0.3)]; J = []
    for k, p, q in Z:
        if k == 'st' or k not in TEXT: continue
        g = [p - 0.15]
        while q - g[-1] > hoechstens: K = [c for c in P if g[-1] + 8 < c <= g[-1] + hoechstens]; g.append(K[-1] if K else g[-1] + hoechstens)
        J += [(k, a, b) for a, b in zip(g, g[1:] + [q + 0.15])]
    V = [wav16(f, f'/tmp/ep{os.getpid()}-{i}.wav', a, b) for i, (_, a, b) in enumerate(J)]; R = {}
    for (k, _, _), e, o in zip(J, erkenne_viele(V), V): R[k] = (R.get(k, '') + ' ' + e['text']).strip(); os.remove(o)
    return x, R


def zweitens(f, D):
    """D: [(Stelle, von, bis, Text, gehört)] → {Stelle: Abweichungen, die auch in drei anderen Ausschnitten rund um das Wort bleiben}"""
    J = []; laut = lambda W: ''.join(map(lautschrift, W))
    for k, p, q, soll, ist in D:
        A, B = norm(soll), norm(ist)
        for op, i, j, u, v in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if op == 'equal' or gleich(A[i:j], B[u:v]): continue
            t = p + (i + j) / 2 / len(A) * (q - p); J.append((k, ' '.join(A[i:j]), ' '.join(B[u:v]), laut(A[max(0, i - 1):j + 1]), [(max(p - 0.2, t - a), min(q + 0.2, t + b)) for a, b in ((7, 7), (10, 5), (5, 10))]))
    V = [wav16(f, f'/tmp/ez{os.getpid()}-{n}-{m}.wav', a, b) for n, x in enumerate(J) for m, (a, b) in enumerate(x[4])]; E = [laut(norm(e['text'])) for e in erkenne_viele(V)] if V else []; R = {}
    for v in V: os.remove(v)
    for n, (k, a, b, L, _) in enumerate(J):
        if not any(L in e for e in E[3 * n:3 * n + 3]): R.setdefault(k, []).append((a, b))
    return R


if __name__ == '__main__':
    for a in sys.argv[1:]:
        N, t = a.split('.'); Z = json.load(open(f'fertig/zeiten{N}.json'))[t]; x, R = mitlesen(f := f'fertig/telc C1 HS Modelltest {a}.mp3', Z); e, _ = rahmen(x); L = []; schlecht = 0
        print(f'== {a}  {int(len(x) / SR) // 60}:{int(len(x) / SR) % 60:02d}, geplant {Z[-1][2]:.1f} s, gemessen {len(x) / SR:.1f} s')
        for k, p, q in Z:
            if k == 'st':
                c = int((p + q) / 2 * 100); leise = e < -52; u = o = min(c, len(e) - 1)
                while u > 0 and leise[u - 1]: u -= 1
                while o < len(e) - 1 and leise[o + 1]: o += 1
                ist = (o - u + 1) / 100; rest = float(np.percentile(e[u + 3:max(o - 3, u + 4)], 99)) if o - u > 8 else 0
                if (q - p > 0.3 and abs(ist - (q - p)) > 0.6) or rest > -55: schlecht += 1; print(f'   !! Pause bei {p:.2f}: geplant {q - p:.2f}, gemessen {ist:.2f} ({rest:.0f} dBFS)')
                continue
            y = x[int(p * SR):int(q * SR)]
            if k not in TEXT: print(f'   {k} {p:.1f}–{q:.1f} s, {lufs(np.concatenate([y] * 3) if q - p < 3 else y)[0]:.1f} LUFS'); continue
            l = lufs(np.concatenate([y] * 3) if q - p < 3 else y)[0]; L.append((k, l, silben(TEXT[k]) / (q - p) * 60, q - p))
        for k, w in zweitens(f, [(k, p, q, TEXT[k], R[k]) for k, p, q in Z if k != 'st' and k in TEXT]).items(): print(f'   {k}: {w}')
        T = [l for _, l, _, _ in L]; M = [r for k, _, r, d in L if d > 12 and k[0].isdigit()]; i, s, _ = lufs(x)
        print(f'   {len(T)} Sprechstellen {min(T):.1f} bis {max(T):.1f} LUFS {[(k, l) for k, l, _, _ in L if abs(l + 16) > 0.7] or ""}, Tempo {min(M):.0f}–{max(M):.0f} Silben/min, auffällige Pausen {schlecht}, ganze Datei {i} LUFS, Spitze {s} dBTP', flush=True)
