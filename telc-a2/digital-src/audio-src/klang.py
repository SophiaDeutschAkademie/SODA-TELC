"""Geräusche, Signaltöne und Radiomusik zu den Hörtexten: was wo zu hören ist (SZENEN) und wie es unter die Stimme gemischt wird.

Aufnahmen: klang/<Name>.mp3 im Arbeitsordner (Nummern zum Herunterladen in klang.json). Töne von Telefon und Zeitzeichen werden hier gerechnet.
Regeln: gut verstehen geht vor – Hintergrund am Telefon rund 20 dB, im Gespräch rund 26 dB, Radiomusik rund 22 dB unter der Stimme, unter Sprache noch einmal leiser;
keine verständlichen Wörter, nichts, was eine Lösung verrät oder ihr widerspricht; kein lautes Geräusch auf dem Lösungswort (ANTWORT).
"""
import difflib, json, os, re, tempfile
import numpy as np
from scipy.signal import fftconvolve, istft, stft
from hoer import SEG, SR, erkenne, filt, lies, lufs, norm, wav16

BAND = 'highpass=f=280:p=2,highpass=f=280:p=2,lowpass=f=3500:p=2,lowpass=f=3500:p=2,aresample=8000,aresample=44100'        # Telefonleitung
DUMPF = 'highpass=f=250:p=2,lowpass=f=650:p=2,lowpass=f=650:p=2,lowpass=f=650:p=2'                                       # Stimmen hinter der Wand: keine Wörter mehr

# Hintergründe: Schichten aus (Aufnahme, Einstellungen). g = relative Lautstärke (dB), von/bis = Ausschnitt (s), hoch = Tonhöhe (< 1 holt Vogelstimmen in den Bereich der
# Telefonleitung), rein = gleichmäßiges Rauschen um so viel dB zurücknehmen, druck = laute Schläge stauchen (Verhältnis), af = ffmpeg-Filter
RAUM = {
 'garten-tel': [('garten', dict(hoch=0.78, rein=16))], 'garten': [('garten', dict(rein=10))], 'hallenbad': [('hallenbad', dict(druck=1.6))], 'kinder': [('kinder', dict(druck=2))],
 'holzhof': [('holzhof', dict())], 'kuechenstudio': [('kuechenstudio', dict(druck=1))], 'zuhause': [('zuhause', dict(von=2.2, bis=8.4)), ('geschirr', dict(g=-2, rein=6))], 'buero': [('buero', dict(druck=2))],
 'strasse': [('strasse', dict()), ('autos', dict(von=8.9, g=2, druck=1.6))],
 'wanduhr': [('wanduhr', dict(af='highpass=f=900:p=2,lowpass=f=7000', druck=1))], 'boutique': [('boutique', dict(druck=1.6))],
 'klavierstimmer': [('*klavierstimmer', dict(druck=2))], 'laden': [('laden', dict(druck=1.6))], 'turnhalle': [('turnhalle', dict(druck=2.5))],
 'zentrale': [('telefonklingeln', dict(g=-2, druck=2)), ('stimmen', dict(g=2, af=DUMPF, druck=2)), ('buero', dict(g=-4, druck=2))],
 'elektro': [('werbung-b', dict(von=9.2, bis=33, af='highpass=f=450:p=2,lowpass=f=2600:p=2', druck=2)), ('elektro', dict(g=-3, von=6.4, druck=1.6))],
 'konzerthaus': [('konzerthaus', dict(druck=1.6))], 'kueche': [('kueche', dict(druck=2.5))], 'rennen': [('rennen', dict(druck=1.6)), ('rennen-b', dict(druck=1.6))], 'studio': [('musik-b', dict(druck=1.6))],
 'glaserei': [('glaserei', dict())], 'berg': [('berg', dict(rein=8, druck=1.6))], 'cafe': [('cafe', dict(rein=5))],
}
# Teil 1: Nummer -> (Hintergrund, Abstand zur Stimme in dB, Nachhall in s). Teil 3: (Hintergrund, Abstand). Teil 2: siehe radio().
SZENEN = {
 1: dict(H1={1: ('garten-tel', 19, 0), 2: ('hallenbad', 20, 1.1), 3: ('kinder', 20, 0), 4: ('holzhof', 18, 0), 5: ('kuechenstudio', 19, 0)}, H3=('cafe', 25),
         H2={0: dict(vor='zeitzeichen'), 6: dict(vor='verkehr'), 7: dict(bett='wettermusik'), 8: dict(nach='lied'), 9: dict(vor='hund', bett='werbung-a'), 10: dict(vor='nachrichten-a')}),
 2: dict(H1={1: ('zuhause', 20, 0), 2: ('buero', 21, 0), 3: ('strasse', 19, 0), 4: ('wanduhr', 20, 0), 5: ('boutique', 21, 0)}, H3=('buero', 27),
         H2={0: dict(vor='jingle-a'), 6: dict(vor='verkehr'), 7: dict(bett='wettermusik'), 8: dict(bett='musik-a'), 9: dict(vor='sport'), 10: dict(vor='nachrichten-b')}),
 3: dict(H1={1: ('strasse', 19, 0), 2: ('klavierstimmer', 20, 0), 3: ('laden', 19, 0), 4: ('turnhalle', 19, 1.5), 5: ('buero', 21, 0)}, H3=('wanduhr', 25),
         H2={0: dict(nach='musik-b'), 6: dict(vor='verkehr'), 7: dict(bett='wettermusik'), 8: dict(bett='gymnastik'), 9: dict(vor='schiff'), 10: dict(bett='werbung-b')}),
 4: dict(H1={1: ('zuhause', 21, 0), 2: ('laden', 19, 0), 3: ('zentrale', 20, 0), 4: ('elektro', 22, 0), 5: ('konzerthaus', 20, 0)}, H3=('garten', 26),
         H2={0: dict(vor='nachrichten-a'), 6: dict(vor='tram'), 7: dict(bett='wettermusik'), 8: dict(vor='jingle-b'), 9: dict(vor='sport'), 10: dict(bett='musik-a')}),
 5: dict(H1={1: ('kueche', 19, 0), 2: ('rennen', 18, 0), 3: ('studio', 22, 0), 4: ('glaserei', 20, 0), 5: ('berg', 19, 0)}, H3=('zuhause', 27),
         H2={0: dict(vor='alarm'), 6: dict(vor='verkehr'), 7: dict(bett='wettermusik'), 8: dict(vor='nachrichten-b'), 9: dict(vor='sport'), 10: dict(vor='muellauto')}),
}
# Lösungswörter von Teil 1 im Sprechtext: hier bleibt der Hintergrund ruhig
ANTWORT = {
 '1-H1-01': 'vier Stühle', '1-H1-02': 'halb sieben', '1-H1-03': 'Parkplatz hinter dem Krankenhaus', '1-H1-04': 'hundertfünfzehn', '1-H1-05': 'sechzehnten Juni',
 '2-H1-01': 'null eins sieben eins, drei neun zwei, null null, vierundsechzig', '2-H1-02': 'neben der Feuerwehr', '2-H1-03': 'Mittwoch', '2-H1-04': 'fünfundsiebzig', '2-H1-05': 'zweiundzwanzigsten April',
 '3-H1-01': 'dicke Decke', '3-H1-02': 'Viertel nach vier', '3-H1-03': 'vierzig', '3-H1-04': 'Pizzeria', '3-H1-05': 'zwölften November',
 '4-H1-01': 'Quast: Q, U, A, S, T', '4-H1-02': 'Hellgrün', '4-H1-03': 'zwanzig vor sechs', '4-H1-04': 'fünfundneunzig', '4-H1-05': 'dreiundzwanzigsten Mai',
 '5-H1-01': 'drei mit', '5-H1-02': 'Spielplatz', '5-H1-03': 'Donnerstag', '5-H1-04': 'hundertachtzig', '5-H1-05': 'Viertel vor vier',
}
# Klänge vor der Radiomeldung: (Lautheit in LUFS, Beginn der Stimme in s, Beginn des Ausblendens in s)
VOR = {'zeitzeichen': (-25, 2.95, 2.9), 'verkehr': (-19, 1.35, 0.95), 'sport': (-19, 1.7, 1.2), 'nachrichten-a': (-20, 2.25, 1.5), 'nachrichten-b': (-20, 2.35, 1.7), 'jingle-a': (-20, 2.3, 1.5), 'jingle-b': (-20, 2.3, 1.5),
       'alarm': (-20, 1.8, 1.1), 'schiff': (-20, 2.35, 1.95), 'tram': (-20, 1.9, 1.2), 'muellauto': (-21, 2.5, 1.9), 'hund': (-20, 1.75, 1.5)}
VORWEG = {'laden': 'ladenglocke'}      # einmal gleich nach dem Signalton: die Glocke an der Ladentür
BETT_AB = {'wettermusik': 3.93, 'werbung-b': 9.2}       # Musik erst ab hier (s): vorher leise oder ohne Rhythmus
BERICHT, PROTOKOLL = [], []; MIND_PAUSE, MIND, MIND_LOESUNG = 8, 15, 22      # Mindestabstand zur Stimme in dB: in Pausen, unter Sprache, auf dem Lösungswort


def db(v): return 10 ** (v / 20)


def auf(x, ziel): return x * db(ziel - lufs(x)[0])


def verlauf(n, *punkte):
    """Lautstärkekurve aus (Zeit in s, dB)."""
    return db(np.interp(np.arange(n) / SR, [p[0] for p in punkte], [p[1] for p in punkte])).astype(np.float32)


def rampe(x, auf_s, ab_s):
    x = x.copy(); a, b = int(auf_s * SR), int(ab_s * SR)
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x


def tonhoehe(x, f): return x if f == 1 else np.interp(np.arange(int(len(x) / f)) * f, np.arange(len(x)), x).astype(np.float32)


def sinus(f, s, ziel): t = np.arange(int(s * SR)) / SR; return rampe(np.sin(2 * np.pi * f * t).astype(np.float32) * db(ziel + 3), 0.008, 0.012)      # für lufs() zu kurz: Vollaussteuerung = -3 LUFS


def klick(ziel=-26):
    """Hörer abnehmen oder auflegen: zwei kurze dumpfe Schläge."""
    z = np.random.default_rng(7); x = np.zeros(int(0.16 * SR), np.float32)
    for t, g in ((0.005, 1.0), (0.062, 0.55)): i = int(t * SR); k = int(0.03 * SR); x[i:i + k] += g * z.standard_normal(k).astype(np.float32) * np.exp(-np.arange(k) / (0.005 * SR))
    x = filt(x, BAND + ',lowpass=f=1800'); return x * db(ziel) / np.abs(x).max() * 1.4


def klavierstimmer():
    """Eine Taste immer wieder, jedes Mal etwas höher, bis sie stimmt; dann die nächste. Aus einer Aufnahme mit sieben Anschlägen."""
    a = rampe(lies('klang/klavierstimmen.mp3')[:7 * SR], 0.004, 0.8); L = []
    for halb in (0, 3, -2, 5):
        f = 2 ** (halb / 12) * 2 ** (np.linspace(-34, 0, int(len(a) / 2 ** (halb / 12) * 1.02)) / 1200); p = np.cumsum(f) - f[0]; L += [np.interp(p[p < len(a) - 1], np.arange(len(a)), a).astype(np.float32), still(0.35)]
    return np.concatenate(L)


def ladenglocke():
    """Glocke an der Ladentür, etwas tiefer, damit sie am Telefon zu hören ist."""
    return rampe(tonhoehe(filt(lies('klang/ladenglocke.mp3'), 'highpass=f=900:p=2'), 0.75), 0.01, 0.3)


def entrauschen(x, tiefe):
    """Gleichmäßiges Rauschen zurücknehmen (Schwelle je Frequenz aus den leisen Stellen), Ereignisse bleiben."""
    Z = stft(x, SR, nperseg=2048, noverlap=1536)[2]; M = np.abs(Z); G = np.sqrt(np.clip(1 - 1.6 * np.percentile(M, 25, axis=1, keepdims=True) / (M + 1e-9), 0, 1)); G = np.maximum(G, db(-tiefe))
    return istft(Z * (G + np.roll(G, 1, 1) + np.roll(G, -1, 1)) / 3, SR, nperseg=2048, noverlap=1536)[1][:len(x)].astype(np.float32)


def schicht(name, g=0, von=0, bis=None, hoch=1, rein=0, druck=3.5, af=None):
    x = globals()[name[1:]]() if name[0] == '*' else lies(f'klang/{name}.mp3')[int(von * SR):int(bis * SR) if bis else None]
    if rein: x = entrauschen(x, rein)
    x = tonhoehe(x, hoch); x = filt(x, af) if af else x
    if druck > 1: x = filt(auf(x, -30), f'acompressor=threshold=-37dB:ratio={druck}:attack=3:release=220:knee=6')
    k = int(0.15 * SR); y = x[:-k].copy(); w = np.linspace(0, np.pi / 2, k); y[:k] = y[:k] * np.sin(w) + x[-k:] * np.cos(w); return auf(y, -30) * db(g)      # nahtlose Schleife


SPEICHER = {}


def raum(name, telefon):
    if (name, telefon) not in SPEICHER:
        L = [schicht(n, **o) for n, o in RAUM[name]]; m = max(map(len, L)); x = sum(np.resize(s, m) for s in L)
        x = np.concatenate([x, x[:SR]]); SPEICHER[name, telefon] = auf(filt(x, BAND if telefon else 'highpass=f=150:p=2'), -30)[:m]
    return SPEICHER[name, telefon]


def pegel(x, s=0.05): n = int(s * SR); m = len(x) // n; return 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12)


def spricht(v, n, ab):
    """0 bis 1: wo gesprochen wird, weich ein- und ausgeblendet (für das Absenken unter der Stimme)."""
    e = pegel(v, 0.02); a = np.convolve((e > e.max() - 34).astype(float), np.ones(9), 'same') > 0; z = np.zeros(n); k = int(0.02 * SR)
    a = np.repeat(a.astype(float), k); z[ab:ab + len(a)] = a[:n - ab]; w = np.hanning(int(0.26 * SR)); return np.clip(fftconvolve(z, w / w.sum(), 'same'), 0, 1)


def loesung(sid, v, cache={}):
    """Zeit des Lösungsworts in der geschnittenen Stimme (s), mit dem Erkenner gesucht."""
    if sid not in ANTWORT: return None
    if sid not in cache:
        f = 'loesung.json'; D = json.load(open(f)) if os.path.exists(f) else {}
        if sid not in D:
            t = erkenne(wav16(v, os.path.join(tempfile.gettempdir(), 'a2-klang.wav'))); aw, at = [], []
            ts = [float(q) for q in re.search(r'"timestamps": \[(.*?)\]', t).group(1).split(',') if q.strip()]; tk = json.loads('[' + re.search(r'"tokens":\[(.*?)\], ?"', t, re.S).group(1) + ']'); W = []
            for a, k in zip(ts, tk):
                if k.startswith(' ') or not W: W.append([k.strip(), a])
                else: W[-1][0] += k
            for w, a in W:
                for k in norm(w): aw.append(k); at.append(a)
            sw, z = norm(SEG[sid]['t']), norm(ANTWORT[sid]); p = max(i for i in range(len(sw)) if sw[i:i + len(z)] == z); ab = {}
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sw, aw, autojunk=False).get_opcodes():
                if op in ('equal', 'replace'): ab.update({i1 + d: min(j2 - 1, j1 + round(d * (j2 - j1) / (i2 - i1))) for d in range(i2 - i1)})
            vor = next(at[ab[i]] for i in range(p, -1, -1) if i in ab); e = next((at[ab[i]] for i in range(p + len(z), len(sw)) if i in ab), len(v) / SR); D[sid] = [vor, e]; json.dump(D, open(f, 'w'))
        cache[sid] = D[sid]
    return cache[sid]


def deckel(b, grenze):
    """Lautstärke (je 20 ms) nirgends über `grenze` (dB, ein Wert je Sample): nimmt nur die lauten Stellen zurück."""
    k = int(0.02 * SR); p = pegel(b, 0.02); g = np.minimum(0, grenze[:len(p) * k:k] - p); g = np.minimum(g, np.minimum(np.roll(g, 1), np.roll(g, -1))); g = np.convolve(np.pad(g, 2, 'edge'), np.hanning(7)[1:-1] / np.hanning(7).sum(), 'valid')
    return b * db(np.interp(np.arange(len(b)), np.arange(len(g)) * k + k / 2, g))


def unterlegen(v, name, abstand, vor_s, nach_s, telefon, sid=None, senken=6, ein=0.05, aus=0.04):
    """Stimme v mit Hintergrund: unter der Stimme `abstand` dB leiser als sie, in den Pausen `senken` dB lauter als unter ihr.
    Die Schleife beginnt dort, wo die deutlichsten Geräusche auf den Anfang und in die Pausen fallen und das Lösungswort frei bleibt."""
    a, n = int(vor_s * SR), int(vor_s * SR) + len(v) + int(nach_s * SR); x = raum(name, telefon); s = spricht(v, n, a); q = 0.05; m = int(n / SR / q); sp = s[(np.arange(m) * q * SR).astype(int)]
    e = 10 ** (pegel(np.resize(x, len(x) * 2), q) / 10); L = int(len(x) / SR / q); los = loesung(sid, v) if sid else None; K = np.zeros(m, bool); t0, t1 = (vor_s + los[0], vor_s + los[1]) if los else (0, 0)
    if los: K[int((t0 - 0.15) / q):int((t1 + 0.1) / q)] = True
    P = sp < 0.3; best = None; dezi = lambda p: 10 * np.log10(p); vorn = int(vor_s / q)
    for o in range(0, L, 4):
        w = np.resize(np.roll(e[:L], -o), m); punkte = dezi(w[P].mean()) + dezi(w[:vorn].mean()) - 2 * dezi(w[~P].mean()) - (max(0, dezi(np.percentile(w[K], 90)) - dezi(np.median(w))) if K.any() else 0)
        if best is None or punkte > best[0]: best = (punkte, o)
    b = auf(np.resize(np.roll(x, -int(best[1] * q * SR)), n), -16.0 - abstand) * db(senken - senken * s)
    if name in VORWEG: z = globals()[VORWEG[name]](); z = auf(filt(z, BAND) if telefon else z, -13.0 - abstand + senken); k = int(0.1 * SR); b[k:k + len(z)] += z * db(-senken * s[k:k + len(z)])
    pv = pegel(v); laut = pv > np.percentile(pv, 95) - 20; stimme = pv[laut].mean()
    grenze = stimme - (MIND_PAUSE + (MIND - MIND_PAUSE) * s)      # Mindestabstand: in Pausen, unter Sprache, auf dem Lösungswort
    if los: k = slice(int((t0 - 0.1) * SR), int((t1 + 0.05) * SR)); grenze[k] = np.minimum(grenze[k], stimme - MIND_LOESUNG)
    b = rampe(deckel(b, grenze).astype(np.float32), ein, aus); y = b.copy(); y[a:a + len(v)] += v; pb = pegel(b[a:a + len(v)]); k = [f'{stimme - np.percentile(pb[laut], p):.0f}' for p in (50, 97)]
    if los: i, j = int(los[0] / 0.05), int(np.ceil(los[1] / 0.05)); k += [f'{stimme - np.percentile(pb[i:j], 95):.0f}']
    BERICHT.append((sid or name, name, *k)); PROTOKOLL.append((sid or name, name, a, v, b, los)); return y


def hall(v, rt, nass=-15):
    """leichter Nachhall eines großen Raums (Nachhallzeit rt)."""
    z = np.random.default_rng(3); t = np.arange(int(rt * 1.1 * SR)) / SR; h = z.standard_normal(len(t)) * 10 ** (-3 * t / rt); h[:int(0.018 * SR)] = 0; h = filt(h.astype(np.float32), 'highpass=f=250,lowpass=f=3800')
    w = fftconvolve(np.concatenate([v, np.zeros(int(0.35 * SR), np.float32)]), h)[:len(v) + int(0.35 * SR)]; w *= db(nass) * np.sqrt((v ** 2).mean() / (w ** 2).mean()); w[:len(v)] += v; return rampe(w.astype(np.float32), 0, 0.12)


def still(s): return np.zeros(int(s * SR), np.float32)


def ansage(v):
    """Automatische Ansage: Freizeichen, abnehmen, Stimme."""
    return np.concatenate([sinus(425, 1.0, -27), still(0.55), klick(), still(0.3), v, still(0.35), klick(-30)])


def nachricht(v, szene, sid):
    """Nachricht auf dem Anrufbeantworter: Signalton, Stimme mit dem Ort des Anrufs, auflegen."""
    name, abstand, _ = szene; return np.concatenate([sinus(1000, 0.45, -25), still(0.12), unterlegen(v, name, abstand, 0.9, 0.6, True, sid), klick()])


def einwurf(name):
    if name == 'zeitzeichen': return np.concatenate([sinus(1000, 0.1, -25), still(0.9), sinus(1000, 0.1, -25), still(0.9), sinus(1000, 0.5, -25), still(0.45)])
    x = lies(f'klang/{name}.mp3')
    if name == 'hund': b = rampe(x[int(0.62 * SR):int(1.08 * SR)], 0.02, 0.12); return np.concatenate([still(0.55), b, still(0.02), tonhoehe(b, 0.94), still(0.6)])
    return x


def radio(v, sid=None, vor=None, bett=None, nach=None):
    """Radiomeldung: Klang davor, Musik unter der Stimme oder Musik danach."""
    z = VOR[vor][1] if vor else 1.7 if bett else 0.0; a = int(z * SR); n = a + len(v); t = n / SR; ende = 5.2 if nach else 2.2 if bett else 0
    rest = np.zeros(n + int(ende * SR), np.float32); pv = pegel(v); laut = pv > np.percentile(pv, 95) - 20; stimme = pv[laut].mean()
    if vor:
        ziel, z, ab = VOR[vor]; x = auf(einwurf(vor), ziel)[:len(rest)]
        if vor != 'zeitzeichen': x = x * verlauf(len(x), (0, 0), (ab, 0), (z, -9), (z + 0.5, -20), (z + 1.6, -60))      # unter der Stimme ausblenden
        rest[:len(x)] += x
    if bett or nach:
        m = lies(f'klang/{bett or nach}.mp3')[int(BETT_AB.get(bett or nach, 0) * SR):]
    if bett:        # Musik: kurz allein, unter der Stimme leise, danach noch einmal etwas lauter und aus
        m = auf(np.resize(m, len(rest)), -20.5); unten = min(-17.5, stimme - MIND - 1 - np.percentile(pegel(m[a:n])[laut], 97)); vorn = -8 if vor else 0
        rest += rampe(m * verlauf(len(m), (0, vorn), (z - 0.45, vorn), (z + 0.1, unten), (t - 0.15, unten), (t + 0.45, -3), (t + 0.9, -3), (t + ende, -50)), 0.12, 0.1)
    if nach:        # Lied nach der Ansage
        b = n - int(0.25 * SR); m = auf(m[:len(rest) - b], -19); rest[b:b + len(m)] += rampe(m * verlauf(len(m), (0, 0), (3.2, 0), (ende + 0.2, -45)), 0.05, 0.1)
    pr = pegel(rest[a:n]); BERICHT.append((sid, ' + '.join(k for k in (vor, bett, nach) if k), *(f'{min(99, stimme - np.percentile(pr[laut], p)):.0f}' for p in (50, 97)))); PROTOKOLL.append((sid, 'radio', a, v, rest, None))
    y = rest.copy(); y[a:n] += v; return y
