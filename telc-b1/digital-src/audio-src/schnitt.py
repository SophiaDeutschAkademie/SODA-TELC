"""Hörverstehen schneiden: python3 schnitt.py 9 10   (im Arbeitsordner mit roh/ und klang/)

roh/<Kennung>.mp3 (Eleven v4) -> fertig/telc B1 Modelltest N.1/.2/.3.mp3 (128 kbit/s, mono, 44,1 kHz, −16 LUFS), dazu fertig/zeiten<N>.json.
`--ohne-klang` lässt alle Geräusche weg (nur Stimmen und Schlussgong).
"""
import json, os, re, subprocess, sys
import numpy as np
import klang
from hoer import SR, ff, lies, lufs, rahmen, segmente, silben, still

S = segmente(); PLAN = []; KLANG = '--ohne-klang' not in sys.argv
ZIEL = {'s': 252, 'd': 246, 't': 268, 'p': 262}       # höchstens so viele Silben/min: Aussage, Durchsage, Gespräch, Moderation
SATZ = {'s': 0.60, 'd': 0.60, 't': 0.48, 'p': 0.55}   # Mindestpause nach einem Satz (s)
MAXF = 1.17                                           # stärker wird nicht verlangsamt
TELEFON = 'highpass=f=290:p=2,highpass=f=290:p=2,lowpass=f=3500:p=2,lowpass=f=3500:p=2,aresample=8000,aresample=44100,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
LAUTSPRECHER = 'highpass=f=170:p=2,lowpass=f=7000:p=2,equalizer=f=2200:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
RADIO = 'highpass=f=85:p=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,equalizer=f=170:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=1.2:g=2,lowpass=f=12000'
WIRKUNG = {'9d56': LAUTSPRECHER, '9d57': TELEFON, '9d58': LAUTSPRECHER, '9d59': TELEFON, '9d60': RADIO,
           '10d56': LAUTSPRECHER, '10d57': TELEFON, '10d58': LAUTSPRECHER, '10d59': TELEFON, '10d60': RADIO}
# Ein falsch gelesener Satz aus einer zweiten Aufnahme: Kennung -> (Datei, Original bis, Original ab, zweite von, zweite bis, dB)
ERSATZ = {'10d56': ('10d56-satz3', 9.912109, 17.253968, 0.158118, 8.106122, -5.2)}


def roh(k):
    x = lies(f'roh/{k}.mp3')
    if k in ERSATZ:
        f, a, b, c, d, g = ERSATZ[k]; i = lambda s: int(round(s * SR)); x = np.concatenate([x[:i(a)], lies(f'roh/{f}.mp3')[i(c):i(d)] * 10 ** (g / 20), x[i(b):]]).astype(np.float32)
    return x


def trimm(x, vor=0.03, nach=0.10):
    e, n = rahmen(x, 10); L = np.where(e > np.percentile(e, 95) - 42)[0]; a = max(0, int(L[0] * n - vor * SR)); b = min(len(x), int((L[-1] + 1) * n + nach * SR)); y = x[a:b].copy()
    k = SR * 8 // 1000; y[:k] *= np.linspace(0, 1, k); k = SR * 50 // 1000; y[-k:] *= np.linspace(1, 0, k); return y


def satzpausen(satz, x, ziel):
    """Stille nach jedem Satzende auf mindestens `ziel` Sekunden bringen; längere Pausen bleiben."""
    e, n = rahmen(x, 5); leise = e < np.percentile(e, 95) - 34; C = []; info = []
    for wort, a0, a1, b0, b1 in satz:
        lo = int((a0 + 0.05) * 200); hi = min(len(e), int(b1 * 200)); best = None; j = lo
        while j < hi:
            if leise[j]:
                a = b = j
                while b < len(e) and leise[b]: b += 1
                while a > 0 and leise[a - 1]: a -= 1
                if best is None or b - a > best[1] - best[0]: best = (a, b)
                j = b
            j += 1
        if best is None:
            m = (int(a1 * 200) + int(b0 * 200)) // 2; q = max(lo, m - 20) + int(np.argmin(e[max(lo, m - 20):m + 21])); best = (q, q + 1)
        l = (best[1] - best[0]) * 0.005; C.append(((best[0] + best[1]) // 2 * n, l)); info.append((wort, round(l, 2)))
    out = []; p = 0; r = SR * 6 // 1000
    for q, l in C:
        if ziel - l < 0.03: continue
        s = x[p:q].copy(); s[-r:] *= np.linspace(1, 0, r); out += [s, still(ziel - l)]; p = q; x = x.copy(); x[p:p + r] *= np.linspace(0, 1, r)
    return np.concatenate(out + [x[p:]]), info


def gleichlaut(x, vor=''):
    """leicht verdichten und auf −16 LUFS bringen"""
    x = ff(x, vor) if vor else x; x = ff(x * 10 ** ((-18.0 - lufs(x)[0]) / 20), 'acompressor=threshold=-18dB:ratio=2:attack=8:release=130:knee=6')
    return x * 10 ** ((-16.0 - lufs(x)[0]) / 20)


FERTIG = {}


def sprich(k):
    """Stimme einer Stelle: Satzpausen, Tempo, Klangweg, Lautheit."""
    if k not in FERTIG:
        art = re.match(r'\d+([a-z])', k).group(1); x, info = satzpausen(S[k]['satz'], roh(k), SATZ[art]); x = trimm(x); s = silben(S[k]['t'])
        vorher = s / (len(x) / SR - 0.13) * 60; f = min(MAXF, max(1.0, vorher / ZIEL[art])); x = x if f < 1.012 else ff(x, f'atempo={1 / f:.5f}'); x = ff(x, 'highpass=f=60:p=2')
        x = gleichlaut(x, WIRKUNG.get(k, '')); PLAN.append((k, S[k]['stimme'], round(vorher), round(f, 3), round(s / (len(x) / SR - 0.13) * 60), info)); FERTIG[k] = x
    return FERTIG[k]


def ansage(k, teile=None):
    """Ansagen; mit `teile` an den langen Pausen ([pause]) zerlegen."""
    if k not in FERTIG: FERTIG[k] = gleichlaut(trimm(ff(lies(f'roh/{k}.mp3'), 'highpass=f=60:p=2')))
    x = FERTIG[k]
    if not teile: return x
    e, n = rahmen(x, 10); L = e < np.percentile(e, 95) - 38; st = []; i = 0
    while i < len(L):
        if L[i]:
            j = i
            while j < len(L) and L[j]: j += 1
            if j - i >= 60 and i > 10 and j < len(L) - 10: st.append((i + j) // 2 * n)
            i = j
        i += 1
    assert len(st) == teile - 1, (k, len(st)); P = [0] + st + [len(x)]; T = [trimm(x[a:b]) for a, b in zip(P, P[1:])]
    T = [t * 10 ** ((-16.0 - lufs(t)[0]) / 20) if len(t) > SR * 1.5 else t for t in T]
    return [t * 10 ** ((-16.3 - lufs(np.concatenate([t, still(0.05)] * 3))[0]) / 20) for t in T]   # kurze Ansagen einzeln angleichen


def schlussgong():
    t = np.arange(int(3.6 * SR)) / SR; y = np.zeros_like(t)
    for f, a, d in ((523.25, 1.0, 1.25), (1046.5, 0.42, 0.75), (1318.5, 0.20, 0.55), (1569.7, 0.16, 0.42), (2093.0, 0.08, 0.30), (261.6, 0.30, 1.35)): y += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    k = int(0.004 * SR); y[:k] *= np.linspace(0, 1, k); k = int(0.6 * SR); y[-k:] *= np.linspace(1, 0, k); y = y.astype(np.float32); return y * 10 ** ((-20.0 - lufs(y)[0]) / 20)


def ablauf(N):
    """Reihenfolge der drei Teile. ('st', Sekunden) = Stille."""
    szene = klang.szene if KLANG else (lambda k, s: s)
    n1 = dict(zip('41 42 43 44 45'.split(), ansage('n1', 5))); n3 = dict(zip('56 57 58 59 60'.split(), ansage('n3', 5))); noch_g, noch_t = ansage('w', 2); E = ansage('e', 4)
    T1 = [('st', 1.0), ('a1', ansage('a1')), ('st', 30.0), (f'{N}p', sprich(f'{N}p')), ('st', 2.5)]
    for k, a in n1.items(): T1 += [('n' + k, a), ('st', 1.2), (f'{N}s{k}', szene(f'{N}s{k}', sprich(f'{N}s{k}'))), ('st', 8.0)]
    T1 += [('e1', E[0]), ('st', 1.5)]
    G = []; tk = sorted(k for k in S if k.startswith(f'{N}t'))
    for i, k in enumerate(tk): G += [(k, sprich(k))] + ([('st', 0.50 if i % 2 == 0 else 0.70)] if i < len(tk) - 1 else [])
    T2 = [('st', 1.0), ('a2', ansage('a2')), ('st', 60.0)] + G + [('st', 8.0), ('wG', noch_g), ('st', 2.5)] + G + [('st', 15.0), ('e2', E[1]), ('st', 1.5)]
    T3 = [('st', 1.0), ('a3', ansage('a3')), ('st', 2.5)]
    for k, a in n3.items(): d = (f'{N}d{k}', szene(f'{N}d{k}', sprich(f'{N}d{k}'))); T3 += [('n' + k, a), ('st', 10.0), d, ('st', 3.5), ('wT', noch_t), ('st', 2.0), d, ('st', 9.0)]
    return T1, T2, T3 + [('e3', E[2]), ('st', 0.8), ('eH', E[3]), ('st', 0.8), ('gong', schlussgong()), ('st', 0.5)]


def bau(N):
    os.makedirs('fertig', exist_ok=True); Z = {}
    for t, T in enumerate(ablauf(N), 1):
        X = []; p = 0; Z[t] = []
        for nm, a in T: y = still(a) if nm == 'st' else a; Z[t].append((nm, p / SR, (p + len(y)) / SR)); X.append(y); p += len(y)
        x = np.concatenate(X); o = f'fertig/telc B1 Modelltest {N}.{t}.mp3'; g = 0.0
        for _ in range(5):   # Lautheit der fertigen Datei auf −16,0 LUFS nachführen
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'aresample=176400,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=44100',
                            '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1', '-metadata', f'title=telc B1 Modelltest {N} – Hörverstehen Teil {t}', '-metadata', 'artist=Sophia Deutsch Akademie',
                            '-metadata', 'album=telc B1 Modelltest', '-metadata', f'track={t}/3', '-id3v2_version', '3', o], input=(x * 10 ** (g / 20)).astype(np.float32).tobytes(), check=True)
            z = lies(o); i, spitze, _ = lufs(z)
            if abs(i + 16.0) < 0.08: break
            g += -16.0 - i
        d = round(len(z) / SR); print(o, f'{d // 60}:{d % 60:02d}', f'{i} LUFS, Spitze {spitze} dBTP', flush=True)
    json.dump(Z, open(f'fertig/zeiten{N}.json', 'w'), ensure_ascii=False)


if __name__ == '__main__':
    for N in [int(a) for a in sys.argv[1:] if a.isdigit()]: bau(N)
    print('Abstand Stimme–Hintergrund in dB (Mitte, lauteste 3 %):', klang.BERICHT)
    for k, name, vorher, f, nachher, info in PLAN: print(f'{k:7s}{name[:16]:17s} {vorher:4d} -> {nachher:4d} Silben/min (Faktor {f:.3f})  Satzpausen {info}')
