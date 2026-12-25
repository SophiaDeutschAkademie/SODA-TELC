"""Hörverstehen schneiden: python3 schnitt.py 9 [10 …]   (im Arbeitsordner mit roh/, bei Runde 20 auch klang/)

roh/<Kennung>.mp3 (Eleven v4) -> fertig/telc C1 HS Modelltest N.1/.2/.3.mp3 (128 kbit/s, mono, 44,1 kHz, −16 LUFS), dazu fertig/zeiten<N>.json.
Jeder Text läuft nur einmal, alle Lesezeiten und die fünf Minuten zum Übertragen sind auf der Aufnahme.
Wie bei telc: kein Hintergrundgeräusch, keine Musik, kein Gong. Ausnahme ist nur, worüber im Text selbst gesprochen wird (KLANG).
"""
import json, os, re, subprocess, sys
import numpy as np
from hoer import SR, angleichen, entrauschen, ff, laut, lies, lies_mit, lufs, rahmen, rauschen, segmente, silben, stille, still, teiltexte

S = segmente(); FERTIG = {}; BERICHT = []
GRENZE = {'s': 285, 'm': 280, 'g': 280, 'v': 262, 'r': 270, 'a': 262, 'n': 999}   # höchstens so viele Silben/min (gemessen an den veröffentlichten telc-Aufnahmen)
LAENGSTE = 1.05      # längste Pause innerhalb eines Beitrags (s)
RAUSCHEN = -66.2     # ab diesem Grundrauschen (dBFS bei −16 LUFS) wird es gesenkt
BEGRENZER = 'aresample=176400,alimiter=limit=%.2f:level=false:attack=3:release=60,aresample=44100'
KLANG = {'20t01': ('vor', 'galopp', -22.0, 0.7), '20t22a': ('nach', 'parkett', -25.0, 0.5)}   # {Teil: (Platz, Geräusch, LUFS, Abstand zur Stimme in s)}


def trimm(x, vor=0.05, nach=0.14):
    e, n = rahmen(x, 10); g = max(np.percentile(e, 95) - 45, np.percentile(e, 3) + 7); L = np.where(e > g)[0]; a = max(0, int(L[0] * n - vor * SR)); b = min(len(x), int((L[-1] + 1) * n + nach * SR))
    y = x[a:b].copy(); k = SR * 12 // 1000; y[:k] *= np.linspace(0, 1, k); k = SR * 70 // 1000; y[-k:] *= np.linspace(1, 0, k); return y


def zerlegen(k):
    """Aufnahme in ihre Teile trennen: ({Teil: (Text, Samples)}, Grundrauschen vorher). Die Grenze liegt in der längsten Stille zwischen dem letzten Wort des einen und dem ersten des nächsten Teils."""
    f = f'roh/{k}.mp3'; x = ff(lies(f), 'highpass=f=60:p=2'); rau = rauschen(x); x = entrauschen(x, 18) if rau > RAUSCHEN else x; T = teiltexte(S[k])
    if len(T) == 1: return {T[0][0]: (T[0][1], x)}, rau
    W = [(w, i) for i, (_, t) in enumerate(T) for w in t.split()]; z = angleichen([w for w, _ in W], lies_mit(f)[1]); e, _ = rahmen(x); p = np.percentile(e, 95); P = []
    for i in range(1, len(T)):
        a = [z[j][1] for j, (_, q) in enumerate(W) if q == i - 1 and z[j]][-1]; b = [z[j][0] for j, (_, q) in enumerate(W) if q == i and z[j]][0]
        Q = [q for q in stille(e, p - 32, 0.2) if q[1] > a - 0.4 and q[0] < b + 0.4]; u, o = max(Q, key=lambda q: q[1] - q[0]); P.append((u + o) / 2)
        if o - u < 0.6: BERICHT.append(f'   !! kurze Trennstelle {T[i - 1][0]}|{T[i][0]}: {o - u:.2f} s')
    P = [0] + P + [len(x) / SR]; return {n: (t, x[int(a * SR):int(b * SR)]) for (n, t), a, b in zip(T, P, P[1:])}, rau


def kuerzen(x, hoechstens=LAENGSTE):
    """Pausen über `hoechstens` Sekunden auf dieses Maß kürzen"""
    e, n = rahmen(x, 10); C = []; g = max(np.percentile(e, 95) - 34, np.percentile(e, 3) + 7)
    for a, b in stille(e, g, hoechstens + 0.05):
        if a > 0.3 and b < len(x) / SR - 0.3: C.append((a + hoechstens / 2, b - hoechstens / 2))
    if not C: return x, 0
    out = []; p = 0; r = SR // 100
    for a, b in C:
        u, o = int(a * SR), int(b * SR); s = x[p:u].copy(); s[-r:] = s[-r:] * np.linspace(1, 0, r) + x[o - r:o] * np.linspace(0, 1, r); out.append(s); p = o
    return np.concatenate(out + [x[p:]]), sum(b - a for a, b in C)


def ebnen(x, staerke=0.85, hoechstens=3.0):
    """Wird jemand im Lauf eines Textes allmählich leiser oder lauter, wird das langsam ausgeglichen (Fenster 6 s, höchstens 3 dB); die Betonung im Satz bleibt."""
    if len(x) < 10 * SR: return x
    y = ff(x, 'highpass=f=38,highshelf=f=1680:g=4'); n = SR // 10; P = (y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1); L = 10 * np.log10(P + 1e-12); ok = L > np.percentile(L, 95) - 20
    lokal = np.array([P[max(0, i - 30):i + 31][ok[max(0, i - 30):i + 31]].mean() if ok[max(0, i - 30):i + 31].any() else P[ok].mean() for i in range(len(P))])
    g = np.clip(staerke * 10 * np.log10(P[ok].mean() / lokal), -hoechstens, hoechstens); g = np.convolve(np.pad(g, 10, 'edge'), np.ones(21) / 21, 'valid')
    return x * 10 ** (np.interp(np.arange(len(x)), (np.arange(len(P)) + 0.5) * n, g) / 20)


def gleichlaut(x, ziel=-16.0):
    """ebnen, leicht verdichten, Spitzen begrenzen und auf `ziel` LUFS bringen. Gemessen wird nach dem Begrenzen, sonst geraten Stimmen mit vielen Spitzen leiser als die übrigen."""
    x = ebnen(x); x = ff(x * 10 ** ((-18.0 - laut(x)) / 20), 'acompressor=threshold=-18dB:ratio=2:attack=8:release=130:knee=6'); g = ziel - laut(x)
    for _ in range(6):
        y = ff(x * 10 ** (g / 20), BEGRENZER % 0.74); i = laut(y)
        if abs(i - ziel) < 0.06: break
        g += ziel - i
    return y


HELL = {}


def hoehen(v):
    """Wie viel dB die Höhen (3–8 kHz) einer dumpfen Stimme angehoben werden: 0 bis 4,5. Gemessen an allen Aufnahmen der Stimme, damit sie überall gleich klingt."""
    if v not in HELL:
        H = []; n = 2048
        for k in [k for k in S if S[k]['v'] == v and os.path.exists(f'roh/{k}.mp3')]:
            x = lies(f'roh/{k}.mp3')[:SR * 70]; F = np.lib.stride_tricks.sliding_window_view(x * 10 ** ((-16 - lufs(x)[0]) / 20), n)[::n] * np.hanning(n)
            f = np.fft.rfftfreq(n, 1 / SR); H.append(10 * np.log10(((np.abs(np.fft.rfft(F, axis=1)) ** 2).mean(0)[(f >= 3000) & (f < 8000)]).sum() / n ** 2 * 4))
        HELL[v] = float(np.clip(0.8 * (-35.5 - np.mean(H)), 0, 4.5))
    return HELL[v] if HELL[v] > 0.7 else 0


def laden(N):
    """Alle Teile einer Runde: Rauschen, Rand, überlange Pausen, Tempo (ein Faktor je Aufnahme), Lautheit"""
    for k in [k for k in S if (k in ('ansagen', 'nummern') and S[k]['teile'][0] not in FERTIG) or re.match(rf'{N}[a-z]', k)]:
        Z, rau = zerlegen(k); T = {n: (t, *kuerzen(trimm(x))) for n, (t, x) in Z.items()}; q = sum(silben(t) for t, _, _ in T.values()) / sum(len(x) for _, x, _ in T.values()) * SR * 60
        f = max(1.0, q / GRENZE[re.sub(r'\d', '', k)[0]]); weg = sum(w for _, _, w in T.values())
        g = hoehen(S[k]['v']); filt = ([f'atempo={1 / f:.5f}'] if f > 1.012 else []) + ([f'highshelf=f=3500:g={g:.1f}:t=s:w=0.6'] if g else [])
        for j, (_, x, _) in T.items(): FERTIG[j] = gleichlaut(ff(x, ','.join(filt)) if filt else x)
        BERICHT.append(f'{k:8s}{S[k]["stimme"][:24]:25s}{len(T):2d} Teile {q:4.0f} Silben/min, Faktor {f:.3f}, Rauschen {rau:.0f} dBFS{" -> gesenkt" if rau > RAUSCHEN else ""}{f", Höhen +{g:.1f} dB" if g else ""}{f", Pausen um {weg:.1f} s gekürzt" if weg else ""}')


def klang(name, ziel):
    """Geräusche zu Runde 20 (Eleven, siehe klang.json). „galopp“: die einzelnen Schläge der Kokosnuss werden im Dreitakt eines Galopps gesetzt, erst näher, dann ferner."""
    x = lies(f'klang/{name}.mp3')
    if name == 'galopp':
        e, _ = rahmen(x, 5); m = e.max(); A = [i for i in range(4, len(e) - 4) if e[i] > m - 14 and e[i] == e[i - 4:i + 5].max()]; A = [a for i, a in enumerate(A) if i == 0 or a - A[i - 1] > 30]; B = []
        for a in A: y = x[int((a * 0.005 - 0.012) * SR):int((a * 0.005 + 0.19) * SR)].copy(); y[-SR // 20:] *= np.linspace(1, 0, SR // 20); B.append(y / np.abs(y).max())
        y = np.zeros(int(4.4 * SR), np.float32); n = 0
        for g in range(8):
            for j, (z, laut) in enumerate(((0.0, 0.62), (0.125, 0.72), (0.262, 1.0))): u = int((0.02 + g * 0.5 + z) * SR); h = np.interp(g + j / 3, [0, 3, 5, 8], [0.35, 1.0, 0.9, 0.18]); s = B[n * 4 % len(B)]; y[u:u + len(s)] += laut * h * s; n += 1
        x = y
    e, n = rahmen(x, 10); L = np.where(e > e.max() - 26)[0]; x = x[max(0, (L[0] - 5) * n):(L[-1] + 30) * n].copy(); k = SR // 5; x[-k:] *= np.linspace(1, 0, k)
    x = ff(x / np.abs(x).max() * 0.5, f'acompressor=threshold=-20dB:ratio={2 if name == "galopp" else 1.4}:attack=0.3:release=60:knee=6'); return x * min(10 ** ((ziel - lufs(x)[0]) / 20), 10 ** (-5 / 20) / np.abs(x).max())


def ablauf(N):
    """Reihenfolge der drei Teile. ('st', Sekunden) = Stille."""
    L = lambda k: (k, FERTIG[k]); T1 = [('st', 1.0), L('a0'), ('st', 1.6), L('a1'), ('st', 60.0)]
    for i in range(1, 9): T1 += [L(f'n{i}'), ('st', 1.8), L(f'{N}s{i}'), ('st', 5.0)]
    K = sorted((k, s['id'][len(str(N))]) for s in S.values() if re.match(rf'{N}[mg]', s['id']) for k, _ in teiltexte(s)); T2 = [('st', 1.0), L('a2'), ('st', 180.0)]
    for i, (k, rolle) in enumerate(K):
        platz, name, ziel, luft = KLANG.get(k, ('', '', 0, 0))
        if platz == 'vor': T2 += [(name, klang(name, ziel)), ('st', luft)]
        T2 += [L(k), ('st', 4.0 if i == len(K) - 1 else luft if platz == 'nach' else 0.45 if rolle == 'm' else 0.65)]
        if platz == 'nach': T2 += [(name, klang(name, ziel)), ('st', luft)]
    A = [k for s in S.values() if re.match(rf'{N}v', s['id']) for k in s['teile']]; T3 = [('st', 1.0), L('a3'), ('st', 60.0), L(f'{N}r1'), ('st', 1.1)]
    for k in A: T3 += [L(k), ('st', 1.0 if k != A[-1] else 1.1)]
    return T1, T2, T3 + [L(f'{N}r2'), ('st', 3.0), L('a4'), ('st', 300.0), L('a5'), ('st', 1.5)]


def bau(N):
    os.makedirs('fertig', exist_ok=True); laden(N); Z = {}
    for t, T in enumerate(ablauf(N), 1):
        X = []; p = 0; Z[t] = []
        for nm, a in T: y = still(a) if nm == 'st' else a; Z[t].append((nm, p / SR, (p + len(y)) / SR)); X.append(y); p += len(y)
        x = np.concatenate(X); o = f'fertig/telc C1 HS Modelltest {N}.{t}.mp3'; g = 0.0; grenze = 0.76
        for _ in range(6):   # Lautheit der fertigen Datei auf −16,0 LUFS nachführen
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', BEGRENZER % grenze,
                            '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1', '-metadata', f'title=telc C1 HS Modelltest {N} – Hörverstehen Teil {t}', '-metadata', 'artist=Sophia Deutsch Akademie',
                            '-metadata', 'album=telc C1 Hochschule Modelltest', '-metadata', f'track={t}/3', '-id3v2_version', '3', o], input=(x * 10 ** (g / 20)).astype(np.float32).tobytes(), check=True)
            z = lies(o); i, spitze, _ = lufs(z)
            if abs(i + 16.0) < 0.08 and spitze < -2.0: break
            g += -16.0 - i; grenze -= 0.02 * (spitze >= -2.0)
        d = round(len(z) / SR); print(o, f'{d // 60}:{d % 60:02d}', f'{i} LUFS, Spitze {spitze} dBTP', flush=True)
    json.dump(Z, open(f'fertig/zeiten{N}.json', 'w'), ensure_ascii=False)


if __name__ == '__main__':
    for N in [int(a) for a in sys.argv[1:] if a.isdigit()]: BERICHT.clear(); bau(N); print('\n'.join(BERICHT))
