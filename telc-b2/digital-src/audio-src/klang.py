"""Szenen in Teil 3: Signaltöne, leiser Hintergrund und Radiomusik, nur wo die Situation sie verlangt. Verständlichkeit geht vor.

szene(Kennung, Stimme) legt die Stimme in ihre Situation. Nachrichten (Teil 1) und Interview (Teil 2) sind Studioaufnahmen: Unter der Sprache liegt dort
nichts, nur vorher und nachher ein kurzes Signal (SIGNAL). Die Aufnahmen der Geräusche liegen im Arbeitsordner unter klang/<Name>.mp3 (klang.json),
Freizeichen, Piepton, Klick und Gong werden gerechnet. BERICHT sammelt den Abstand Stimme–Hintergrund (Mitte und lauteste 3 %).
"""
import numpy as np
from scipy.signal import fftconvolve
from hoer import SR, ff, lies, lufs, rahmen, still

TELEFON_BAND = 'highpass=f=290:p=2,highpass=f=290:p=2,lowpass=f=3400:p=2,lowpass=f=3400:p=2,aresample=8000,aresample=44100'
BERICHT = []

# Hintergrund: Name -> Schichten (Aufnahme, Einstellungen, dB)
RAUM = {
    'stadtfest': [('stadtfest', dict(druck=2), 0), ('altstadt', dict(druck=2.5), -7)],
    'messe': [('messe', dict(druck=2), 0)],
    'praxis': [('rezeption', dict(druck=3), 0)],
    'buero': [('buero', dict(druck=3), 0)],
    'meer': [('meer', dict(druck=3), 0)],
    'freizeitpark': [('freizeitpark', dict(druck=2.5), 0), ('karussell', dict(druck=2.5), -6)],
    'tischlerei': [('tischlerei', dict(druck=3), 0)],
    'rennen': [('rennen', dict(druck=2), 0)],
    'reisebus': [('reisebus', dict(druck=3), 0)],
}
# Runde -> Signal vor und nach den Nachrichten, vor und nach dem Interview
SIGNAL = {8: ('nachrichten-a', 'sport'), 9: ('nachrichten-b', 'jingle-a'), 10: ('nachrichten-c', 'jingle-b'), 11: ('nachrichten-d', 'jingle-c'),
          12: ('nachrichten-e', 'jingle-d')}


def szene(k, s):
    """s: fertige Stimme (schon mit Telefon-, Lautsprecher- oder Radioklang)."""
    # Durchsagen: Gong, Menschenmenge, Lautsprecher mit etwas Nachhall
    if k == '8d57': return davor(unter(hall(s, 0.55, -21), 'stadtfest', 22, 2.9, 1.0, k=k), gong((523.25, 659.26, 783.99), 0.42, 0.75, -24), 0.8)
    if k == '9d57': return davor(unter(hall(s, 1.2, -17), 'messe', 22, 2.9, 1.0, k=k), gong((783.99, 659.26, 523.25), 0.42, 0.75, -24), 0.8)
    if k == '10d60': return davor(unter(hall(s, 0.7, -20), 'freizeitpark', 22, 2.9, 1.0, k=k), gong((659.26, 523.25), 0.5, 0.8, -24), 0.8)
    if k == '11d59': return unter(hall(s, 0.6, -20), 'rennen', 22, 1.8, 1.0, k=k)                                 # Start eines Radrennens: ohne Gong
    if k == '12d58': return davor(unter(hall(s, 0.25, -23), 'reisebus', 23, 2.0, 0.9, k=k), klick(-26), 1.45)      # im Bus: Mikrofon wird eingeschaltet
    # Anrufbeantworter und Mailbox: Piepton, sehr leise der Raum des Anrufers, Auflegen
    ort = {'8d58': 'praxis', '9d56': 'buero', '10d59': 'meer', '11d57': 'tischlerei', '12d56': 'buero'}.get(k)
    if ort: return np.concatenate([sinus(1000, 0.45, -25), still(0.15), unter(s, ort, 24, 0.6, 0.45, True, ein=0.05, aus=0.04, k=k), klick()])
    # Telefonansage: Freizeichen, Abheben, ohne Hintergrund
    if k in ('8d60', '9d58', '10d56', '11d60', '12d59'): return np.concatenate([sinus(425, 1.0, -27), still(0.9), klick(), still(0.35), s, still(0.35), klick(-30)])
    # Radiowerbung: Musik, unter der Stimme leise, mit eigenem Schluss
    if k == '8d56': return musik(s, 'werbung-a', 1.8, 3.4, 22, k=k)
    if k == '9d59': return musik(s, 'werbung-b', 1.9, 3.0, 22, k=k)
    if k == '10d57': return musik(s, 'klassik', 2.4, 3.2, 22, k=k)
    if k == '11d58': return musik(s, 'werbung-c', 1.9, 3.2, 22, druck=4, k=k)
    if k == '12d60': return zuvor(musik(s, 'cafe', 2.6, 3.9, 22, rest=-32, k=k), 'kaffeebohnen', -27, 1.2)         # Kaffeebohnen rasseln, dann Musik
    # Radiotipp: Musik nur vor und nach der Stimme
    if k == '8d59': return musik(s, 'musik-a', 2.6, 4.3, None, k=k)
    if k == '9d60': return musik(s, 'weihnachtsblaeser', 3.4, 4.0, None, k=k)
    if k == '10d58': return musik(s, 'floete', 2.8, 4.6, None, k=k)
    if k == '11d56': return musik(s, 'tanzorchester', 2.8, 3.6, None, k=k)
    if k == '12d57': return musik(s, 'raetsel', 2.8, 3.6, None, k=k)
    return s


def signal(name, ziel, bis=-46):
    """kurzes Radiosignal, endet, wenn es verklungen ist"""
    x = lies(f'klang/{name}.mp3'); e, n = rahmen(x, 10); i = np.where(e > e.max() + bis)[0]; return auf(rampe(x[i[0] * n:(i[-1] + 1) * n], 0.002, 0.25), ziel)


# --- Werkzeug -----------------------------------------------------------------
def db(q):
    return 10 ** (q / 20)


def auf(x, ziel):
    return x * db(ziel - lufs(x)[0])


def pegel(x, s=0.05):
    n = int(s * SR); m = len(x) // n; return 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)


def rampe(x, ein, aus):
    x = x.copy(); a, b = int(ein * SR), int(aus * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def kurve(n, *p):
    """Lautstärkekurve aus (Sekunde, dB)-Punkten."""
    return db(np.interp(np.arange(n) / SR, [q[0] for q in p], [q[1] for q in p])).astype(np.float32)


# --- Signaltöne ---------------------------------------------------------------
def sinus(f, s, ziel):
    t = np.arange(int(s * SR)) / SR; return rampe(np.sin(2 * np.pi * f * t).astype(np.float32) * db(ziel + 3), 0.008, 0.012)


def klick(ziel=-27):
    z = np.random.default_rng(7); x = np.zeros(int(0.16 * SR), np.float32)
    for t, g in ((0.005, 1.0), (0.062, 0.55)):
        i = int(t * SR); k = int(0.03 * SR); x[i:i + k] += g * z.standard_normal(k).astype(np.float32) * np.exp(-np.arange(k) / (0.005 * SR))
    x = ff(x, TELEFON_BAND + ',lowpass=f=1800'); return x * db(ziel) / np.abs(x).max() * 1.4


def glocke(f, s, d):
    t = np.arange(int(s * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (d * q)) for r, a, q in ((1, 1, 1), (2, 0.35, 0.6), (3.01, 0.12, 0.35), (4.2, 0.05, 0.2)))
    k = int(0.004 * SR); y[:k] *= np.linspace(0, 1, k); return y.astype(np.float32)


def gong(toene, abstand, d, ziel, ende=0.9):
    n = int((abstand * (len(toene) - 1) + ende + d) * SR); y = np.zeros(n, np.float32)
    for i, f in enumerate(toene): a = int(i * abstand * SR); g = glocke(f, (n - a) / SR, d); y[a:a + len(g)] += g[:n - a]
    return auf(rampe(y, 0, 0.35), ziel)


def davor(y, signal, bei):
    """Signal bei Sekunde `bei` in die Mischung legen (vor der Stimme)."""
    z = y.copy(); i = int(bei * SR); z[i:i + len(signal)] += signal[:len(z) - i]; return z


def zuvor(y, name, ziel, ueber):
    """Geräusch vor die Mischung setzen; die letzten `ueber` Sekunden liegen schon unter dem Anfang."""
    x = lies(f'klang/{name}.mp3'); e, n = rahmen(x, 10); i = np.where(e > np.percentile(e, 95) - 25)[0]; g = auf(rampe(x[max(0, i[0] - 3) * n:(i[-1] + 4) * n], 0.03, 0.12), ziel)
    v = len(g) - int(ueber * SR); z = np.concatenate([np.zeros(v, np.float32), y]); z[:len(g)] += g; return z


# --- Hintergrund --------------------------------------------------------------
FERTIG = {}


def schicht(name, druck=3.5, af=None):
    x = lies(f'klang/{name}.mp3'); x = ff(x, af) if af else x
    x = ff(auf(x, -30), f'acompressor=threshold=-37dB:ratio={druck}:attack=3:release=220:knee=6')
    k = int(0.15 * SR); y = x[:-k].copy(); w = np.linspace(0, np.pi / 2, k); y[:k] = y[:k] * np.sin(w) + x[-k:] * np.cos(w); return auf(y, -30)   # nahtlose Schleife


def raum(name, telefon):
    if (name, telefon) not in FERTIG:
        L = [schicht(n, **o) * db(g) for n, o, g in RAUM[name]]; m = max(map(len, L)); x = sum(np.resize(s, m) for s in L); x = np.concatenate([x, x[:SR]])
        FERTIG[name, telefon] = auf(ff(x, TELEFON_BAND if telefon else 'highpass=f=120:p=2'), -30)[:m]
    return FERTIG[name, telefon]


def spricht(s, n, ab):
    """Kurve 0–1: Wird gerade gesprochen?"""
    e = pegel(s, 0.02); a = np.convolve((e > e.max() - 34).astype(float), np.ones(9), 'same') > 0; z = np.zeros(n); k = int(0.02 * SR); a = np.repeat(a.astype(float), k)
    z[ab:ab + len(a)] = a[:n - ab]; w = np.hanning(int(0.26 * SR)); return np.clip(fftconvolve(z, w / w.sum(), 'same'), 0, 1)


def deckel(b, grenze):
    """Laute Einzelgeräusche unter der Grenze halten."""
    k = int(0.02 * SR); p = pegel(b, 0.02); g = np.minimum(0, grenze[:len(p) * k:k] - p); g = np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1)))
    g = np.convolve(np.pad(g, 2, 'edge'), np.hanning(7)[1:-1] / np.hanning(7).sum(), 'valid'); return b * db(np.interp(np.arange(len(b)), np.arange(len(g)) * k + k / 2, g))


def melden(k, name, s, hintergrund):
    pv = pegel(s); laut = pv > np.percentile(pv, 95) - 20; pb = pegel(hintergrund)
    BERICHT.append((k, name, *(round(min(99, pv[laut].mean() - np.percentile(pb[laut], q))) for q in (50, 97))))


def unter(s, name, abstand, vor, nach, telefon=False, senken=5, ein=0.3, aus=0.5, k=''):
    """Stimme mit Hintergrund, der `abstand` dB leiser ist; `vor`/`nach` Sekunden nur Raum, unter der Stimme `senken` dB leiser.
    Die Schleife beginnt dort, wo laute Geräusche möglichst in Sprechpausen fallen."""
    a, n = int(vor * SR), int(vor * SR) + len(s) + int(nach * SR); x = raum(name, telefon); sp = spricht(s, n, a); q = 0.05; m = int(n / SR / q)
    S = sp[(np.arange(m) * q * SR).astype(int)]; e = 10 ** (pegel(np.resize(x, len(x) * 2), q) / 10); L = int(len(x) / SR / q); P = S < 0.3; best = None
    for o in range(0, L, 4):
        w = np.resize(np.roll(e[:L], -o), m); p = 10 * np.log10(w[P].mean()) - 10 * np.log10(np.percentile(w[~P], 97))
        if best is None or p > best[0]: best = (p, o)
    b = auf(np.resize(np.roll(x, -int(best[1] * q * SR)), n), -16.0 - abstand) * db(senken - senken * sp)
    pv = pegel(s); stimme = pv[pv > np.percentile(pv, 95) - 20].mean(); b = rampe(deckel(b, stimme - (9 + 8 * sp)).astype(np.float32), ein, aus)
    melden(k, name, s, b[a:a + len(s)]); y = b.copy(); y[a:a + len(s)] += s; return y


def hall(s, rt, nass):
    z = np.random.default_rng(3); t = np.arange(int(rt * 1.1 * SR)) / SR; h = z.standard_normal(len(t)) * 10 ** (-3 * t / rt); h[:int(0.02 * SR)] = 0
    h = ff(h.astype(np.float32), 'highpass=f=250,lowpass=f=4200'); n = len(s) + int(0.5 * SR); w = fftconvolve(np.concatenate([s, np.zeros(int(0.5 * SR), np.float32)]), h)[:n]
    w *= db(nass) * np.sqrt((s ** 2).mean() / (w ** 2).mean()); w[:len(s)] += s; return rampe(w.astype(np.float32), 0, 0.12)


def musik(s, name, vorn, hinten, abstand, ziel=-21, rest=-45, druck=None, k=''):
    """Radiomusik: `vorn` Sekunden vor der Stimme, `hinten` Sekunden danach mit dem eigenen Schluss des Stücks.
    `abstand` in dB = Musik auch unter der Stimme (Werbung), None = unter der Stimme ausgeblendet (Radiotipp). Das Stück endet, wo es `rest` dB unter dem lauten Teil
    verklungen ist. `druck` gleicht laute und leise Teile des Stücks an."""
    a = int(vorn * SR); h = int(hinten * SR); n = a + len(s) + h; m = auf(lies(f'klang/{name}.mp3'), ziel)
    if druck: m = auf(ff(m, f'acompressor=threshold={ziel - 10}dB:ratio={druck}:attack=4:release=180:knee=6'), ziel)
    e, r = rahmen(m, 20)
    i = np.where(e > np.percentile(e, 95) + rest)[0]; m = m[(i[0] if i[0] > 10 else 0) * r:(i[-1] + 1) * r]; m = rampe(m, 0, 0.5) if rest > -45 else m   # Stille am Anfang weg
    pv = pegel(s); laut = pv > np.percentile(pv, 95) - 20; t = (a + len(s)) / SR
    if abstand is None:
        y = np.zeros(n, np.float32); v = m[:int((vorn + 1.6) * SR)]; y[:len(v)] += v * kurve(len(v), (0, 0), (vorn - 0.7, 0), (vorn, -9), (vorn + 0.6, -24), (vorn + 1.5, -60))
        z = m[-(h + int(0.35 * SR)):]; y[n - len(z):] += z * kurve(len(z), (0, -60), (0.15, -18), (0.8, 0), (hinten, 0))
    else:
        x = int(1.5 * SR); mitte = n // 2; assert mitte + x <= len(m), (k, name); y = np.zeros(n, np.float32); w = np.linspace(0, np.pi / 2, x)   # Anfang und Schluss des Stücks, Übergang unter der Stimme
        y[:mitte + x] = m[:mitte + x]; y[mitte:mitte + x] *= np.cos(w); z = m[-(n - mitte):].copy(); z[:x] *= np.sin(w); y[mitte:] += z
        unten = pv[laut].mean() - abstand - np.percentile(pegel(y[a:a + len(s)])[laut], 70)
        y *= kurve(n, (0, 0), (vorn - 0.5, 0), (vorn + 0.05, unten), (t - 0.05, unten), (t + 0.45, -1), (t + hinten, -1))
    y = rampe(y.astype(np.float32), 0.01, 0.03); melden(k, name, s, y[a:a + len(s)]); y[a:a + len(s)] += s; return y
