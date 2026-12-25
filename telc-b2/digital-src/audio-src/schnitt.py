"""Hörverstehen schneiden: python3 schnitt.py 8 9   (im Arbeitsordner mit roh/ und klang/)

roh/<Kennung>.mp3 (Eleven v4) -> fertig/telc B2 Modelltest N.1/.2/.3.mp3 (128 kbit/s, mono, 44,1 kHz, −16 LUFS), dazu fertig/zeiten<N>.json.
Jeder Text läuft nur einmal, alle Lese- und Markierpausen sind auf der Aufnahme. `--ohne-klang` lässt Hintergrund, Musik und Signale weg.
"""
import json, os, re, subprocess, sys
import numpy as np
import klang
from hoer import HERE, SR, ff, lies, lufs, rahmen, segmente, silben, still

S = segmente(); PLAN = []; KLANG = '--ohne-klang' not in sys.argv
SATZ = {'m': 0.45, 't': 0.34, 'd': 0.42}      # Mindestpause nach einem Satz (s): Nachrichten, Interview, kurze Texte
DURCHSAGE = ('8d57', '9d57', '10d60', '11d59', '12d58')   # Lautsprecher: ruhiger, Satzpause mindestens 0,6 s
SCHNELL = {'d': 318, 'durchsage': 300, 't': 300}   # höchstens so viele Silben/min; das Interview wird an die eigene Stimme angeglichen (±9 %), im Mittel höchstens 300
LANGSAMER = {'8t12': 1.06}                    # einzelne Stellen, an denen eine wichtige Zahl sonst zu flüchtig klingt
TELEFON = 'highpass=f=290:p=2,highpass=f=290:p=2,lowpass=f=3500:p=2,lowpass=f=3500:p=2,aresample=8000,aresample=44100,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
LAUTSPRECHER = 'highpass=f=170:p=2,lowpass=f=7000:p=2,equalizer=f=2200:t=q:w=1.1:g=2.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
RADIO = 'highpass=f=85:p=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,equalizer=f=170:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=1.2:g=2,lowpass=f=12000'
WIRKUNG = {'8d56': RADIO, '8d57': LAUTSPRECHER, '8d58': TELEFON, '8d59': RADIO, '8d60': TELEFON,
           '9d56': TELEFON, '9d57': LAUTSPRECHER, '9d58': TELEFON, '9d59': RADIO, '9d60': RADIO,
           '10d56': TELEFON, '10d57': RADIO, '10d58': RADIO, '10d59': TELEFON, '10d60': LAUTSPRECHER,
           '11d56': RADIO, '11d57': TELEFON, '11d58': RADIO, '11d59': LAUTSPRECHER, '11d60': TELEFON,
           '12d56': TELEFON, '12d57': RADIO, '12d58': LAUTSPRECHER, '12d59': TELEFON, '12d60': RADIO}
GRUSS = {12: 2}                               # Begrüßung der Nachrichten aus zwei Sätzen (sonst einer)
ERSATZ = {12: {'56': (10, '59')}}             # zweiter Satz („Sie hören eine Nachricht auf Ihrem Anrufbeantworter.“) aus der deutlicheren Aufnahme
# Anweisungen und Schlussansage (Anneke, Eleven v4) stehen seit Modelltest 6 fest: Datei, von, bis (s)
ANSAGEN = {'a1': ('6.1', 0.95, 34.20), 'a2': ('6.2', 0.95, 34.60), 'a3': ('6.3', 0.95, 27.35), 'e': ('6.3', 336.40, 339.40)}
NUMMERN = '56 57 58 59 60'.split()


def trimm(x, vor=0.03, nach=0.10):
    e, n = rahmen(x, 10); L = np.where(e > np.percentile(e, 95) - 42)[0]; a = max(0, int(L[0] * n - vor * SR)); b = min(len(x), int((L[-1] + 1) * n + nach * SR)); y = x[a:b].copy()
    k = SR * 8 // 1000; y[:k] *= np.linspace(0, 1, k); k = SR * 50 // 1000; y[-k:] *= np.linspace(1, 0, k); return y


def satzpausen(satz, x, ziel):
    """Stille nach jedem Satzende auf mindestens `ziel` Sekunden bringen (Zahl oder Liste je Satzende); längere Pausen bleiben."""
    ziel = ziel if isinstance(ziel, list) else [ziel] * len(satz)
    e, n = rahmen(x, 5); leise = e < np.percentile(e, 95) - 34; C = []; info = []
    for (wort, a0, a1, b0, b1), z in zip(satz, ziel):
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
        l = (best[1] - best[0]) * 0.005; C.append(((best[0] + best[1]) // 2 * n, l, z)); info.append((wort, round(l, 2)))
    out = []; p = 0; r = SR * 6 // 1000
    for q, l, z in C:
        if z - l < 0.03: continue
        s = x[p:q].copy(); s[-r:] *= np.linspace(1, 0, r); out += [s, still(z - l)]; p = q; x = x.copy(); x[p:p + r] *= np.linspace(0, 1, r)
    return np.concatenate(out + [x[p:]]), info


def gleichlaut(x, vor=''):
    """leicht verdichten und auf −16 LUFS bringen"""
    x = ff(x, vor) if vor else x; x = ff(x * 10 ** ((-18.0 - lufs(x)[0]) / 20), 'acompressor=threshold=-18dB:ratio=2:attack=8:release=130:knee=6')
    return x * 10 ** ((-16.0 - lufs(x)[0]) / 20)


def tempo(k):
    """Silben/min der Aufnahme ohne Stille am Rand"""
    e, _ = rahmen(lies(f'roh/{k}.mp3')); L = np.where(e > np.percentile(e, 95) - 38)[0]; return silben(S[k]['t']) / (L[-1] - L[0] + 1) * 6000


FERTIG = {}; MITTEL = {}


def faktor(k, art):
    """> 1 = langsamer, < 1 = schneller"""
    q = tempo(k)
    if k in LANGSAMER: return LANGSAMER[k]
    if art == 'd': return max(1.0, q / SCHNELL['durchsage' if k in DURCHSAGE else 'd'])
    if art == 'm': return 1.0
    v = S[k]['v']
    if v not in MITTEL: MITTEL[v] = float(np.mean([tempo(j) for j in S if S[j]['v'] == v and re.match(r'\d+t', j)]))
    r = q / MITTEL[v]; return max(1.0, MITTEL[v] / SCHNELL['t']) * (r / 1.09 if r > 1.09 else r / 0.91 if r < 0.91 else 1.0)


def sprich(k):
    """Stimme einer Stelle: Satzpausen, Tempo, Klangweg, Lautheit."""
    if k not in FERTIG:
        art = re.match(r'\d+([a-z])', k).group(1); satz = S[k]['satz']; ziel = [0.6 if k in DURCHSAGE else SATZ[art]] * len(satz)
        if art == 'm' and k.endswith('m1'): ziel[GRUSS.get(int(k[:-2]), 1) - 1] = 1.0     # nach der Begrüßung
        if art == 'm' and k.endswith('m6'): ziel[-1] = 1.0    # vor der Verabschiedung
        x, info = satzpausen(satz, lies(f'roh/{k}.mp3'), ziel); x = trimm(x); f = faktor(k, art); x = x if abs(f - 1) < 0.012 else ff(x, f'atempo={1 / f:.5f}'); x = ff(x, 'highpass=f=60:p=2')
        x = gleichlaut(x, WIRKUNG.get(k, '')); PLAN.append((k, S[k]['stimme'], round(tempo(k)), round(f, 3), info)); FERTIG[k] = x
    return FERTIG[k]


def ansage(k):
    if k not in FERTIG: f, a, b = ANSAGEN[k]; x = lies(os.path.join(HERE, f'../../telc B2 Modelltest {f}.mp3')); FERTIG[k] = gleichlaut(trimm(x[int(a * SR):int(b * SR)]))
    return FERTIG[k]


def nummern(N):
    """„Nummer 56. Sie hören …“: eine Aufnahme mit langen Pausen, an jedem zweiten Satzende geteilt"""
    def teile(M):
        k = f'{M}n'; x = ff(lies(f'roh/{k}.mp3'), 'highpass=f=60:p=2'); z = S[k]['satz']; assert len(z) == 9, len(z)
        P = [0] + [int((q[2] + q[3]) / 2 * SR) for q in z] + [len(x)]; return {n: (x[P[2 * i]:P[2 * i + 1]], x[P[2 * i + 1]:P[2 * i + 2]]) for i, n in enumerate(NUMMERN)}
    A = teile(N)
    for n, (M, m) in ERSATZ.get(N, {}).items(): A[n] = (A[n][0], teile(M)[m][1])
    return {n: gleichlaut(trimm(np.concatenate(a))) for n, a in A.items()}


def schlussgong():
    t = np.arange(int(3.6 * SR)) / SR; y = np.zeros_like(t)
    for f, a, d in ((523.25, 1.0, 1.25), (1046.5, 0.42, 0.75), (1318.5, 0.20, 0.55), (1569.7, 0.16, 0.42), (2093.0, 0.08, 0.30), (261.6, 0.30, 1.35)): y += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    k = int(0.004 * SR); y[:k] *= np.linspace(0, 1, k); k = int(0.6 * SR); y[-k:] *= np.linspace(1, 0, k); y = y.astype(np.float32); return y * 10 ** ((-20.0 - lufs(y)[0]) / 20)


def ablauf(N):
    """Reihenfolge der drei Teile. ('st', Sekunden) = Stille."""
    szene = klang.szene if KLANG else (lambda k, s: s); news, sendung = klang.SIGNAL[N]
    sig = lambda name, ziel, vor, nach: [('st', vor), ('signal', klang.signal(name, ziel)), ('st', nach)] if KLANG else []
    T1 = [('st', 1.0), ('a1', ansage('a1')), ('st', 30.0)] + sig(news, -20, 0, 0.35)
    for i in range(1, 7): T1 += [(f'{N}m{i}', sprich(f'{N}m{i}'))] + ([('st', 2.5)] if i < 6 else [])
    T1 += sig(news, -22, 0.5, 0) + [('st', 12.0)]
    T2 = [('st', 1.0), ('a2', ansage('a2')), ('st', 60.0)] + sig(sendung, -20, 0, 0.35)
    for i in range(1, 30): T2 += [(f'{N}t{i:02d}', sprich(f'{N}t{i:02d}'))] + ([('st', 0.45 if i % 2 else 0.65)] if i < 29 else [])
    T2 += sig(sendung, -22, 0.5, 0) + [('st', 12.0)]
    T3 = [('st', 1.0), ('a3', ansage('a3')), ('st', 3.0)]; Z = nummern(N)
    for n in NUMMERN: T3 += [('n' + n, Z[n]), ('st', 8.0), (f'{N}d{n}', szene(f'{N}d{n}', sprich(f'{N}d{n}'))), ('st', 15.0)]
    return T1, T2, T3 + [('e', ansage('e')), ('st', 0.8), ('gong', schlussgong()), ('st', 0.5)]


def bau(N):
    os.makedirs('fertig', exist_ok=True); Z = {}
    for t, T in enumerate(ablauf(N), 1):
        X = [(nm, still(a) if nm == 'st' else a) for nm, a in T]; P = np.cumsum([0] + [len(y) for _, y in X]); Z[t] = [(nm, p / SR, q / SR) for (nm, _), p, q in zip(X, P, P[1:])]
        o = f'fertig/telc B2 Modelltest {N}.{t}.mp3'; g = 0.0; K = np.zeros(len(X)); reden = [j for j, (nm, _) in enumerate(X) if nm not in ('st', 'signal', 'gong')]
        for _ in range(6):   # Lautheit in der fertigen Datei nachführen: jede Sprechstelle und die ganze Datei auf −16,0 LUFS
            x = np.concatenate([y * 10 ** (k / 20) for (_, y), k in zip(X, K)])
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'aresample=176400,alimiter=limit=0.76:level=false:attack=3:release=60,aresample=44100',
                            '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1', '-metadata', f'title=telc B2 Modelltest {N} – Hörverstehen Teil {t}', '-metadata', 'artist=Sophia Deutsch Akademie',
                            '-metadata', 'album=telc B2 Modelltest', '-metadata', f'track={t}/3', '-id3v2_version', '3', o], input=(x * 10 ** (g / 20)).astype(np.float32).tobytes(), check=True)
            z = lies(o); i, spitze, _ = lufs(z); L = np.array([lufs(np.tile(z[P[j]:P[j + 1]], 1 if P[j + 1] - P[j] > 3 * SR else 3))[0] for j in reden])
            if abs(i + 16.0) < 0.08 and np.abs(L + 16.0).max() < 0.25: break
            g += -16.0 - i; K[reden] += np.clip(i - L, -1.0, 1.0)
        d = round(len(z) / SR); print(o, f'{d // 60}:{d % 60:02d}', f'{i} LUFS, Spitze {spitze} dBTP, Sprechstellen {L.min():.1f} bis {L.max():.1f}', flush=True)
    json.dump(Z, open(f'fertig/zeiten{N}.json', 'w'), ensure_ascii=False)


if __name__ == '__main__':
    for N in [int(a) for a in sys.argv[1:] if a.isdigit()]: bau(N)
    print('Abstand Stimme–Hintergrund in dB (Mitte, lauteste 3 %):', klang.BERICHT)
    for k, name, vorher, f, info in PLAN: print(f'{k:7s}{name[:16]:17s} {vorher:4d} Silben/min (Faktor {f:.3f})  Satzpausen {info}')
