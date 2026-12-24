"""Fertige MP3 Stelle für Stelle prüfen: python3 endpruefung.py 9.1 9.2 9.3 …   (im Arbeitsordner mit fertig/)

Liest jede Stelle mit dem Erkenner mit, misst die Lautheit jeder Stelle und ob die Pausen leer und lang genug sind.
"""
import json, re, sys
import numpy as np
from hoer import SR, diff, erkenne, lies, lufs, rahmen, segmente, wort

S = segmente()
TEXT = {'wG': 'Sie hören das Gespräch jetzt noch einmal.', 'wT': 'Sie hören jetzt den Text noch einmal.', 'e1': 'Ende von Teil eins.', 'e2': 'Ende von Teil zwei.', 'e3': 'Ende von Teil drei.',
        'eH': 'Ende des Testteils Hörverstehen.'}
for a in sys.argv[1:]:
    N, t = a.split('.'); Z = json.load(open(f'fertig/zeiten{N}.json'))[t]; f = f'fertig/telc B1 Modelltest {a}.mp3'; x = lies(f); e, _ = rahmen(x); L = []; pausen = 0; gelesen = {}
    print(f'== {a}  {len(x) / SR:.1f} s, geplant {Z[-1][2]:.1f} s')
    for k, p, q in Z:
        if k == 'st':
            c = int((p + q) / 2 * 100); leise = e < -52; u = o = min(c, len(e) - 1)
            while u > 0 and leise[u - 1]: u -= 1
            while o < len(e) - 1 and leise[o + 1]: o += 1
            ist = (o - u + 1) / 100; rest = float(np.percentile(e[u + 3:max(o - 3, u + 4)], 99)) if o - u > 8 else 0
            if (q - p > 0.3 and abs(ist - (q - p)) > 0.45) or rest > -55: pausen += 1; print(f'   Pause bei {p:.2f}: geplant {q - p:.2f}, gemessen {ist:.2f} ({rest:.0f} dBFS)')
            continue
        y = x[int(p * SR):int(q * SR)]
        if k == 'gong': print(f'   Schlussgong {p:.1f}–{q:.1f} s, {lufs(y)[0]:.1f} LUFS'); continue
        kurz = bool(re.match(r'(n\d\d|w|e)', k)); L.append((kurz, lufs(np.concatenate([y] * 3) if q - p < 3 else y)[0]))
        if k not in gelesen:
            soll = TEXT.get(k) or (f'Nummer {wort(int(k[1:]))}.' if re.match(r'n\d\d$', k) else S[k]['t']); gelesen[k] = diff(soll, erkenne(f, p - 0.15, q + 0.15))
            if gelesen[k]: print(f'   {k}: {gelesen[k]}')
    T = [l for kurz, l in L if not kurz]; K = [l for kurz, l in L if kurz]; i, s, _ = lufs(x)
    print(f'   Texte {min(T):.1f} bis {max(T):.1f} LUFS, kurze Ansagen {min(K):.1f} bis {max(K):.1f} LUFS, auffällige Pausen {pausen}, ganze Datei {i} LUFS, Spitze {s} dBTP', flush=True)
