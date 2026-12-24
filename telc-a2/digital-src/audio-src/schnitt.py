"""Hörtexte schneiden: roh/<Kennung>.mp3 -> fertig/telc A2 Modelltest N.1/.2/.3.mp3 (128 kbit/s, mono, -16 LUFS).

python3 schnitt.py 6       Das Tempo der Stimmen bleibt, wie es ist; nur zu kurze Satzpausen werden verlängert.
Hören 1 klingt wie am Telefon, Hören 2 wie im Radio, Hören 3 wie ein Gespräch im Raum. Geräusche, Signaltöne und Musik kommen aus klang.py (klang/<Name>.mp3).
"""
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np
from hoer import SEG, SR, erkenne, filt, lies, lufs, norm, rahmen, stille, wav16
from klang import BERICHT, SZENEN, ansage, hall, nachricht, radio, still, unterlegen

PAUSE = {'H1': 0.70, 'H2': 0.65, 'H3': 0.50}       # Mindestpause nach einem Satz (s)
FERN = {5: 'E'}                                    # Hören 3 ist ein Telefongespräch: Anfangsbuchstabe der Stimme am anderen Ende
TELEFON = 'highpass=f=280:p=2,highpass=f=280:p=2,lowpass=f=3500:p=2,lowpass=f=3500:p=2,aresample=8000,aresample=44100,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5'
RADIO = 'highpass=f=85:p=2,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,equalizer=f=170:t=q:w=1:g=1.5,equalizer=f=3400:t=q:w=1.2:g=2,lowpass=f=12000'
CACHE = 'woerter.json'; ASR = json.load(open(CACHE)) if os.path.exists(CACHE) else {}; FERTIG = {}


def worte(sid):
    """Wörter der Aufnahme mit Anfangszeit."""
    if sid not in ASR:
        t = erkenne(wav16(f'roh/{sid}.mp3', os.path.join(tempfile.gettempdir(), 'a2-schnitt.wav')))
        ts = [float(v) for v in re.search(r'"timestamps": \[(.*?)\]', t).group(1).split(',') if v.strip()]; tk = json.loads('[' + re.search(r'"tokens":\[(.*?)\], ?"', t, re.S).group(1) + ']'); L = []
        for a, k in zip(ts, tk):
            if k.startswith(' ') or not L: L.append([k.strip(), a])
            else: L[-1][0] += k
        ASR[sid] = L; json.dump(ASR, open(CACHE, 'w'), ensure_ascii=False)
    return ASR[sid]


def trimm(x):
    r, n = rahmen(x); i = np.where(r > np.percentile(r, 95) * 10 ** (-42 / 20))[0]; y = x[max(0, i[0] * n - SR * 4 // 100):min(len(x), (i[-1] + 1) * n + SR * 12 // 100)].copy()
    k = SR * 8 // 1000; y[:k] *= np.linspace(0, 1, k); k = SR * 60 // 1000; y[-k:] *= np.linspace(1, 0, k); return y


def satzpausen(sid, x, ziel):
    """An jedem Satzende im Skript die stille Stelle suchen und auf mindestens `ziel` Sekunden bringen."""
    aw, at, sw, ende, ab = [], [], [], [], {}
    for w, a in worte(sid):
        for k in norm(w): aw.append(k); at.append(a)
    for m in re.finditer(r'\S+', SEG[sid]['t']):
        k = norm(m.group()); sw += k
        if k and re.search(r'[.!?]["“]?$', m.group()): ende.append(len(sw) - 1)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, aw, autojunk=False).get_opcodes():
        if op == 'equal': ab.update({i1 + d: j1 + d for d in range(i2 - i1)})
        elif op == 'replace': ab.update({i1 + d: min(j2 - 1, j1 + round(d * (j2 - j1) / (i2 - i1))) for d in range(i2 - i1)})
    r, n = rahmen(x, 5); leise = r < np.percentile(r, 95) * 10 ** (-38 / 20); stellen = []
    for e in ende:
        if e + 1 >= len(sw): continue
        v = next((ab[i] for i in range(e, -1, -1) if i in ab), None); h = next((ab[i] for i in range(e + 1, len(sw)) if i in ab), None)
        if v is None or h is None: print('Satzende nicht gefunden:', sid, sw[e]); continue
        lo, hi = int((at[v] + 0.08) * 200), int((at[h] + 0.12) * 200); hi = min(max(hi, lo + 20), len(r)); best = None; i = lo
        while i < hi:
            if leise[i]:
                a = b = i
                while a > 0 and leise[a - 1]: a -= 1
                while b < len(r) and leise[b]: b += 1
                if best is None or b - a >= best[1] - best[0]: best = (a, b)
                i = b
            i += 1
        if best is None: q = lo + int(np.argmin(np.convolve(r[lo:hi], np.ones(5) / 5, 'same'))); best = (q, q + 1)
        stellen.append(((best[0] + best[1]) // 2 * n, (best[1] - best[0]) * 0.005))
    out, p, k = [], 0, SR * 6 // 1000
    for q, lang in stellen:
        if ziel - lang < 0.04: continue
        s = x[p:q].copy(); s[-k:] *= np.linspace(1, 0, k); out += [s, np.zeros(int((ziel - lang) * SR), np.float32)]; p = q; x[p:p + k] *= np.linspace(0, 1, k)
    return np.concatenate(out + [x[p:]])


def sprich(sid, teil=None, wirkung=None, nachhall=0):
    if (sid, wirkung) not in FERTIG:
        x = lies(f'roh/{sid}.mp3'); x = trimm(satzpausen(sid, x, PAUSE[teil]) if teil else x)
        if nachhall: x = hall(x, nachhall)
        if wirkung: x = filt(x, wirkung)
        x = filt(x * 10 ** ((-18.0 - lufs(x)[0]) / 20), 'acompressor=threshold=-18dB:ratio=2:attack=8:release=130:knee=6')
        FERTIG[sid, wirkung] = x * 10 ** (((-16.0 if len(x) > SR * 1.5 else -16.8) - lufs(x)[0]) / 20)
    return FERTIG[sid, wirkung]


def nummern():
    """„Zuerst ein Beispiel.“, „Nummer eins.“ … aus einer einzigen Aufnahme (A-nummern) schneiden."""
    x = lies('roh/A-nummern.mp3'); r, n = rahmen(x); s = [(a + b) // 2 * n for a, b in stille(r < np.percentile(r, 95) * 10 ** (-38 / 20), 30) if a > 20 and b < len(r) - 20]
    T = [trimm(x[a:b]) for a, b in zip([0] + s, s + [len(x)])]; N = ['beispiel', '1', '2', '3', '4', '5', 'nochmal', '6', '7', '8', '9', '10']; assert len(T) == 12, len(T)
    g = 10 ** ((-16.0 - lufs(np.concatenate(T))[0]) / 20); return {k: t * g for k, t in zip(N, T)}


def bau(N):
    NR = nummern(); A = lambda k: sprich('A-' + k); Z1, Z2, Z3 = SZENEN[N]['H1'], SZENEN[N]['H2'], SZENEN[N]['H3']; NUR = {1: [], 2: [], 3: []}      # NUR = die Stimmen allein, für die Lautstärke der Datei

    def v(k, x): NUR[k].append(x); return x
    T1 = [still(1.0), v(1, A('start')), still(1.6), v(1, A('t1')), still(30), v(1, NR['beispiel']), still(0.9), ansage(v(1, sprich(f'{N}-H1-00', 'H1', TELEFON))), still(4.0)]
    for i in range(1, 6): sid = f'{N}-H1-{i:02d}'; s = sprich(sid, 'H1', TELEFON, Z1[i][2]); x = nachricht(s, Z1[i], sid); T1 += [v(1, NR[str(i)]), still(0.9), x, still(3.0), v(1, NR['nochmal']), still(0.7), x, still(10.0)]; NUR[1] += [s, s]
    T2 = [still(1.0), v(2, A('t2')), still(30), v(2, NR['beispiel']), still(0.9), radio(v(2, sprich(f'{N}-H2-00', 'H2', RADIO)), f'{N}-H2-00', **Z2[0]), still(4.0)]
    for i in range(6, 11): T2 += [v(2, NR[str(i)]), still(0.9), radio(v(2, sprich(f'{N}-H2-{i:02d}', 'H2', RADIO)), f'{N}-H2-{i:02d}', **Z2[i]), still(10.0)]
    D = []; Z = sorted(s for s in SEG if s.startswith(f'{N}-H3-'))
    for sid in Z:
        t = SEG[sid]['t'].strip(); D += [sprich(sid, 'H3', TELEFON if sid[-1] == FERN.get(N) else None), still(0.22 if t.endswith('?') else 0.28 if t.endswith('!') else 0.34)]
    s = np.concatenate(D[:-1]); D = unterlegen(s, Z3[0], Z3[1], 1.0, 1.1, False, None, 3, 0.8, 1.0); NUR[3] += [s, s]
    T3 = [still(1.0), v(3, A('t3')), still(0.9), v(3, sprich(f'{N}-sit')), still(0.9), v(3, A('t3lesen')), still(30), D, still(10.0), v(3, A('nochmal')), still(1.2), D, still(20.0), v(3, A('ende')), still(1.5)]
    os.makedirs('fertig', exist_ok=True)
    for k, T in enumerate((T1, T2, T3), 1):
        x = np.concatenate(T); g = -16.0 - lufs(np.concatenate(NUR[k]))[0]; ziel = lufs(x)[0] + g; o = f'fertig/telc A2 Modelltest {N}.{k}.mp3'
        for _ in range(4):          # Verstärkung nachstellen, bis die Stimmen in der fertigen Datei bei -16 LUFS liegen
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'aresample=176400,alimiter=limit=0.80:level=false:attack=3:release=60,aresample=44100', '-c:a', 'libmp3lame', '-b:a', '128k', '-ac', '1',
                            '-metadata', f'title=telc A2 Modelltest {N} – Hören Teil {k}', '-metadata', 'artist=Sophia Deutsch Akademie', '-metadata', 'album=telc A2 Modelltest', '-id3v2_version', '3', o], input=(x * 10 ** (g / 20)).astype(np.float32).tobytes(), check=True)
            z = lies(o); i, p = lufs(z)
            if abs(i - ziel) < 0.12: break
            g += ziel - i
        s = round(len(z) / SR); print(o, f'{s // 60}:{s % 60:02d}', f'LUFS {i} (Ziel {ziel:.1f})  Spitze {p}', flush=True)
    print('Abstand Stimme–Hintergrund in dB: unter Sprache, an den lautesten Stellen, auf dem Lösungswort')
    for b in BERICHT: print('  ', *b)
    BERICHT.clear()


if __name__ == '__main__':
    for N in sys.argv[1:]: bau(int(N))
