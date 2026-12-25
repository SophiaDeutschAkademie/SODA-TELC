"""Gedruckter Text -> gesprochener Text: Zahlen, Jahreszahlen, Titel und Abkürzungen als Wörter.

sprich(text) gibt den Text so zurück, wie ihn die Stimme lesen soll. Danach steht keine Ziffer mehr darin.
"""
import re

EINS = 'null eins zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn'.split()
ZEHN = ' zehn zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig'.split(' ')
ORD = {1: 'ersten', 3: 'dritten', 7: 'siebten', 8: 'achten'}


def zahl(n, ende=True):
    """Grundzahl als Wort; ende=False: „ein“ statt „eins“ (vor einem weiteren Wortteil)"""
    if n < 20: return 'ein' if n == 1 and not ende else EINS[n]
    if n < 100: e, z = n % 10, n // 10; return (zahl(e, False) + 'und' if e else '') + ZEHN[z]
    if n < 1000: h, r = divmod(n, 100); return (zahl(h, False) if h > 1 else '') + 'hundert' + (zahl(r, ende) if r else '')
    if n < 1000000: t, r = divmod(n, 1000); return (zahl(t, False) if t > 1 else '') + 'tausend' + (zahl(r, ende) if r else '')
    raise ValueError(n)


def jahr(n):
    return zahl(n // 100) + 'hundert' + (zahl(n % 100) if n % 100 else '') if 1100 <= n < 2000 else zahl(n)


def ordnung(n):
    return ORD.get(n) or (zahl(n) + ('ten' if n < 20 else 'sten'))


# feste Ersetzungen vor den Zahlen (Titel und Abkürzungen)
FEST = [('Prof. Dr. Annegret', 'Professorin Doktor Annegret'), ('Prof. Dr.', 'Professor Doktor'), ('Dr. ', 'Doktor '), ('USB-C', 'U-S-B-C'), ('FCKW', 'F-C-K-W')]


def sprich(t):
    for a, b in FEST: t = t.replace(a, b)
    t = re.sub(r'(\d{1,3})[\s\u00a0\u202f\u2009](\d{3})(?!\d)', r'\1\2', t)                              # 69 000 -> 69000
    t = re.sub(r'(\d{1,2})\. (?=(?:Jahrhundert|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\w*)', lambda m: ordnung(int(m[1])) + ' ', t)

    def ziffer(m):
        n = int(m[1]); nach = t[m.end():m.end() + 14]; menge = re.match(r'\s*(Prozent|Mark|Gramm|Meter|Milliarden|Millionen|statt)', nach)
        w = jahr(n) if len(m[1]) == 4 and 1100 <= n < 2100 and not menge else zahl(n)
        return w[0].upper() + w[1:] if m.start() == 0 or re.search(r'[.!?:]["“]?\s+$', t[:m.start()]) else w
    t = re.sub(r'(\d+)', ziffer, t); assert not re.search(r'\d', t), t; return t


if __name__ == '__main__':
    for x in ('Im 18. Jahrhundert', 'am 5. Mai 1966', '1662 veröffentlichte', 'kostete im August 69 000 und', 'im Jahr 301 für', 'nur noch 150 statt 175 Gramm', '1569', '2001', '1904', 'bis 2050 mehr',
              'seit 2017 ein 246 Meter hoher', 'vom 11. September 2001', 'Raum 214', 'Prof. Dr. Annegret Sommerfeld', 'Ende des 19. Jahrhunderts'): print(x, '->', sprich(x))
