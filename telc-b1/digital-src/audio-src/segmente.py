"""Aufnahmeliste (segmente.json) um eine Runde ergänzen: python3 segmente.py 11=<Ordner>/content.py [12=…]

content.py ist die Textquelle der PDF (Projektdokument claude/telc-B1-Modelltest-…-content.py) mit HV1_INTRO, HV1_TEXTS, HV2_TURNS und HV3_TEXTS.
Kennungen: a1–a3 Anweisungen, n1/n3 Nummern, w Wiederholung, e Ende, Np Moderation in Teil 1, Ns41–45, Nt01–18 Gespräch, Nd56–60.
Was schon aufgenommen ist, bleibt stehen. Am Ende stehen die neuen Stellen und die Zahl der Zeichen (0,5 Credits je Zeichen).
"""
import importlib.util, sys
from hoer import segmente, sichern

ANSAGE = ('m1xJVQ4AuvhAWXoSQdeA', 'Anneke')   # dieselbe Stimme in allen Runden
# Runde: Stelle -> (Stimme, Name). 13 Stimmen je Runde, keine doppelt; Frau und Mann wie auf Seite 23 der PDF.
STIMMEN = {
    9: {'p': ('A4sNSe9rxi7b8dct5Llg', 'Tilmann Roth'), '41': ('zvyy63RNSf5TkjmNRMDJ', 'Hannah'), '42': ('ACMp1hg7ZfMxI58VUD5N', 'Dennis Hoffmann'), '43': ('X3pPkRqi74RbpbXMpacI', 'Sabine'),
        '44': ('HROO9x9bYZ0OmKaT5WNl', 'Kai'), '45': ('nztoarMvjgs3c0c5DINJ', 'Oma Elisabeth'), 'M': ('Ns3AEOIovhjdrxad17pt', 'Elke Collins'), 'R': ('yR6YPi6ytQSGBZ0uKFQl', 'Heribert'),
        '56': ('J2pDWBc4LN4AHYCPxbNu', 'Tatjana'), '57': ('Fftx7E5hQ0N8c7dfdNpd', 'Erik Johannsen'), '58': ('9MLjOjbrwIMZcHHFZlFc', 'Soraya'), '59': ('l3wF4hDUcjT7hT0uB4mm', 'Peter'),
        '60': ('DEZHhPbmb8LVZmWufkCh', 'Anna Broadcast')},
    10: {'p': ('WHaUUVTDq47Yqc9aDbkH', 'ENNIAH'), '41': ('iiABcyfvsoqbxubwCKFM', 'Victoria'), '42': ('GpMEuRGYD0oLjmn4ptQZ', 'Jonas Falk'), '43': ('oZ93adalcGPeqhpETMt5', 'Kimi'),
         '44': ('JYudphO8UYOu2c2dTwFg', 'Vincent Berg'), '45': ('4YKI1ONIhgWEKHyAHYPC', 'Susanne K'), 'M': ('nNYsW9btUgH3ncgkfzdY', 'Tim Talker'), 'W': ('5w7OG77X4YR7wSEEwuqX', 'Maria Deutsch'),
         '56': ('TvDDcKH69YmNQBNwAYoT', 'Harald Wilhelmer'), '57': ('ViKqgJNeCiWZlYgHiAOO', 'Annika'), '58': ('cUNmvfLD2G6l2g628j6f', 'Sam'), '59': ('6CS8keYmkwxkspesdyA7', 'Ramona'),
         '60': ('6Php1W7m1g4NQF6t6mjF', 'Theo Tanne')},
}
ALS_WORT = [('Notrufnummer 112', 'Notrufnummer eins eins zwei')]   # Zahlen, die v4 sonst falsch liest


def main():
    S = segmente(); neu = []
    for a in sys.argv[1:]:
        n, pfad = a.split('=', 1); n = int(n)
        spec = importlib.util.spec_from_file_location(f'mt{n}', pfad); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
        T = [(f'{n}p', 'p', C.HV1_INTRO)] + [(f'{n}s{nr}', nr, t) for nr, _, t in C.HV1_TEXTS]
        T += [(f'{n}t{i:02d}', wer, t) for i, (wer, t) in enumerate(C.HV2_TURNS, 1)] + [(f'{n}d{nr}', nr, t) for nr, _, t in C.HV3_TEXTS]
        for k, wer, t in T:
            for alt, wert in ALS_WORT: t = t.replace(alt, wert)
            v, name = STIMMEN[n][wer]
            if k in S and S[k]['t'] == t and S[k]['v'] == v: continue
            S[k] = {'id': k, 'v': v, 'stimme': name, 't': t}; neu.append(k)
    sichern(S); print(len(neu), 'neue Stellen:', *neu); print(sum(len(S[k]['t']) for k in neu), 'Zeichen')


if __name__ == '__main__':
    main()
