"""Szenen: Signaltöne und leiser Hintergrund passend zur Situation. Verständlichkeit geht vor.

szene(Kennung, Stimme) legt die Stimme in ihre Situation. Die Aufnahmen der Geräusche liegen im Arbeitsordner unter klang/<Name>.mp3 (klang.json),
Signaltöne werden gerechnet. BERICHT sammelt den Abstand Stimme–Hintergrund (Mitte und lauteste 3 %).
"""
import numpy as np
from scipy.signal import fftconvolve
from hoer import SR, ff, lies, lufs, still

TELEFON_BAND = 'highpass=f=290:p=2,highpass=f=290:p=2,lowpass=f=3400:p=2,lowpass=f=3400:p=2,aresample=8000,aresample=44100'
BERICHT = []

# Hintergrund: Name -> Schichten (Aufnahme, Einstellungen, dB)
RAUM = {
    'innenstadt': [('strasse', dict(druck=2.5), 0), ('altstadt', dict(druck=2.5), -4)],
    'altstadt': [('altstadt', dict(druck=2.5), 0)],
    'halle': [('halle', dict(druck=5), 0), ('turnhalle', dict(druck=4), -8)],
    'theater': [('theater', dict(druck=2.5), 0)],
    'speisesaal': [('speisesaal', dict(druck=4.5), 0)],
    'reisebus': [('reisebus', dict(druck=2, af='highpass=f=70:p=2'), 0)],
    'buero': [('buero', dict(druck=2.5), 0)],
    'rezeption': [('rezeption', dict(druck=2.5), 0)],
}


def szene(k, s):
    """s: fertige Stimme (schon mit Telefon-, Lautsprecher- oder Radioklang)."""
    # Teil 1: Umfrage auf der Straße, sehr leise
    if 's4' in k: return unter(s, 'innenstadt' if k[0] == '9' else 'altstadt', 28, 0.5, 0.6, senken=3, ein=0.4, aus=0.5, k=k)
    # Teil 3: Durchsagen
    if k == '9d56': return davor(unter(hall(s, 1.0, -17), 'halle', 22, 2.9, 0.9, k=k), gong((783.99, 659.26, 523.25), 0.42, 0.75, -24), 0.7)
    if k == '9d58': return davor(unter(hall(s, 0.9, -18), 'theater', 22, 3.0, 0.9, k=k), gong((329.63, 261.63), 0.75, 1.0, -24), 0.6)
    if k == '10d58': return davor(unter(hall(s, 0.8, -18), 'speisesaal', 22, 2.5, 0.9, k=k), gong((659.26, 523.25), 0.55, 0.75, -24), 0.6)
    if k == '10d56': return davor(unter(s, 'reisebus', 23, 1.3, 0.9, senken=3, k=k), klick(-24), 0.85)
    # Teil 3: Mailbox (Signalton, Raum des Anrufers, Auflegen) und Telefonansage (Freiton, Abheben, ohne Hintergrund)
    if k in ('9d57', '10d57'):
        return np.concatenate([sinus(1000, 0.45, -25), still(0.15), unter(s, 'buero' if k == '9d57' else 'rezeption', 20, 0.7, 0.5, True, ein=0.05, aus=0.04, k=k), klick()])
    if k in ('9d59', '10d59'): return np.concatenate([sinus(425, 1.0, -27), still(0.6), klick(), still(0.35), s, still(0.35), klick(-30)])
    # Teil 3: Radio
    if k == '9d60': return musik(s, 'musik-a', 2.0, 2.4, abstand=21, ziel=-21, k=k)
    if k == '10d60': return musik(s, 'blaskapelle', 2.6, 2.6, abstand=None, ziel=-21, k=k)
    return s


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


def musik(s, name, vorn, hinten, abstand=None, ziel=-20, k=''):
    """Radiomusik: `vorn` Sekunden allein, unter der Stimme `abstand` dB leiser (None = ausgeblendet), danach `hinten` Sekunden."""
    a = int(vorn * SR); n = a + len(s) + int(hinten * SR); m = lies(f'klang/{name}.mp3'); pv = pegel(s); laut = pv > np.percentile(pv, 95) - 20; t = (a + len(s)) / SR
    if abstand is None:
        v = auf(m[:int((vorn + 2.2) * SR)], ziel); y = np.zeros(n, np.float32); y[:len(v)] += v * kurve(len(v), (0, 0), (vorn - 0.55, 0), (vorn, -9), (vorn + 0.6, -22), (vorn + 1.9, -60))
        h0 = int(t * SR) - int(0.25 * SR); q = int(9.0 * SR); h = auf(m[q:q + n - h0], ziel)
        y[h0:h0 + len(h)] += rampe(h * kurve(len(h), (0, -14), (0.45, 0), (hinten - 1.0, 0), (hinten + 0.25, -40)), 0.05, 0.1)
    else:
        m = auf(np.resize(m, n), ziel); unten = pv[laut].mean() - abstand - np.percentile(pegel(m[a:a + len(s)])[laut], 70)
        y = rampe(m * kurve(n, (0, 0), (vorn - 0.5, 0), (vorn + 0.05, unten), (t - 0.1, unten), (t + 0.5, -2), (t + hinten - 1.2, -2), (t + hinten, -45)), 0.15, 0.1)
    melden(k, name, s, y[a:a + len(s)]); y = y.astype(np.float32); y[a:a + len(s)] += s; return y
