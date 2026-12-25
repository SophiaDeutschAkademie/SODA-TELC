"""Fertige MP3 Stelle für Stelle prüfen: python3 endpruefung.py 8.1 8.2 8.3 …   (im Arbeitsordner mit fertig/)

Liest jede Stelle mit dem Erkenner mit, misst die Lautheit jeder Stelle und ob die Pausen leer und lang genug sind.
"""
import json, re, sys
import numpy as np
from hoer import SR, diff, erkenne, lies, lufs, rahmen, segmente

S = segmente(); A = lambda teil, was, von, zeit: (f'Hörverstehen, Teil {teil}. Sie hören {was} Entscheiden Sie beim Hören, ob die Aussagen {von} richtig oder falsch sind. Markieren Sie Ihre Lösungen auf dem '
    f'Antwortbogen bei den Aufgaben {von}. Markieren Sie Plus gleich richtig und Minus gleich falsch auf dem Antwortbogen.' + (f' Lesen Sie jetzt die Aufgaben {von}. Sie haben dazu {zeit} Sekunden Zeit.' if zeit else ''))
TEXT = {'a1': A('1', 'nun eine Nachrichtensendung. Dazu sollen Sie fünf Aufgaben lösen. Sie hören die Nachrichtensendung nur einmal.', '41 bis 45', 30),
        'a2': A('2', 'ein Rundfunk-Interview. Dazu sollen Sie zehn Aufgaben lösen. Sie hören dieses Interview nur einmal.', '46 bis 55', 60),
        'a3': A('3', 'jetzt fünf kurze Texte. Dazu sollen Sie fünf Aufgaben lösen. Sie hören diese Ansagen nur einmal.', '56 bis 60', 0), 'e': 'Ende des Testteils Hörverstehen.'}


def soll(k, N):
    if k in TEXT: return TEXT[k]
    if re.match(r'n\d\d$', k): return re.split(r'\s*\[long pause\]\s*', S[f'{N}n']['t'])[int(k[1:]) - 56]
    return S[k]['t']


if __name__ == '__main__':
    for a in sys.argv[1:]:
        N, t = a.split('.'); Z = json.load(open(f'fertig/zeiten{N}.json'))[t]; f = f'fertig/telc B2 Modelltest {a}.mp3'; x = lies(f); e, _ = rahmen(x); L = []; pausen = 0
        print(f'== {a}  {len(x) / SR:.1f} s, geplant {Z[-1][2]:.1f} s')
        for k, p, q in Z:
            if k == 'st':
                c = int((p + q) / 2 * 100); leise = e < -52; u = o = min(c, len(e) - 1)
                while u > 0 and leise[u - 1]: u -= 1
                while o < len(e) - 1 and leise[o + 1]: o += 1
                ist = (o - u + 1) / 100; rest = float(np.percentile(e[u + 3:max(o - 3, u + 4)], 99)) if o - u > 8 else 0
                if q - p > 1.9: print(f'   Pause {p:7.2f} s: geplant {q - p:5.2f}, gemessen {ist:5.2f}')
                if (q - p > 0.3 and abs(ist - (q - p)) > 0.6) or rest > -55: pausen += 1; print(f'   !! Pause bei {p:.2f}: geplant {q - p:.2f}, gemessen {ist:.2f} ({rest:.0f} dBFS)')
                continue
            y = x[int(p * SR):int(q * SR)]; l = lufs(np.concatenate([y] * 3) if q - p < 3 else y)[0]
            if k in ('gong', 'signal'): print(f'   {k} {p:.1f}–{q:.1f} s, {l:.1f} LUFS'); continue
            L.append((k, l)); w = diff(soll(k, N), ' '.join(erkenne(f, u - (0.15 if i == 0 else 0), o + (0.15 if o == q else 0)) for i, (u, o) in enumerate([(p, q)])))
            if w: print(f'   {k}: {w}')
        T = [l for _, l in L]; i, s, _ = lufs(x); print(f'   {len(T)} Sprechstellen {min(T):.1f} bis {max(T):.1f} LUFS {[(k, l) for k, l in L if abs(l + 16) > 0.7] or ""}, auffällige Pausen {pausen}, ganze Datei {i} LUFS, Spitze {s} dBTP', flush=True)
