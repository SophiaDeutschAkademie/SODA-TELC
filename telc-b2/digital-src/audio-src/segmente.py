"""Aufnahmeliste (segmente.json) um eine Runde ergänzen: python3 segmente.py 8 [9 …]

Textquelle ist hoertexte-N.json (hier oder noch unter ../in-arbeit/). Kennungen: a1–a3 Anweisungen, e Schluss, Nn Nummern und Situationen in Teil 3,
Nm1–Nm6 Meldungen in Sendereihenfolge (die erste mit Begrüßung, die letzte mit Verabschiedung), Nt01–Nt29 Interview, Nd56–Nd60 kurze Texte.
Was schon aufgenommen ist, bleibt stehen. Am Ende stehen die neuen Stellen und die Zahl der Zeichen (0,5 Credits je Zeichen).
"""
import json, os, sys
from hoer import HERE, segmente, sichern

ANSAGE = ('m1xJVQ4AuvhAWXoSQdeA', 'Anneke')   # dieselbe Stimme in allen Runden
# Runde: Rolle -> (Stimme, Name). 8 Stimmen je Runde und die Ansagestimme, keine doppelt und keine aus einer früheren Runde (auch nicht 6 und 7).
STIMMEN = {
    8: {'news': ('wGD81UtSGECIRSWQjH8X', 'Stefan Rank'), 'M': ('vl67BWhZHh0QyG35TvXt', 'Robby'), 'gast': ('gVOibprogMfmHVVyo5r6', 'Corinna Core'),
        '56': ('GboUS6lvk5l3QlALJMRL', 'Jens Hentschel'), '57': ('qsEcR8IqZUmxT1rxm9G9', 'Hartmut Werner'), '58': ('a9xTHeUqm2s31ct5pQck', 'Silke'),
        '59': ('mDRP1h6KfUD1XAUJxqr0', 'Doreen Pelz'), '60': ('iEO9cGszaIjDeIaW2Ywk', 'Emily E.')},
    9: {'news': ('hOBDmVrVUuqtp1I3KsIq', 'Jane'), 'M': ('b7rYqIwPfdKfLiwkAgFs', 'Juli'), 'gast': ('76ZsWRKclBS6MNPWxaLc', 'Volker'),
        '56': ('DXnPgGs5huxMEWkm71e9', 'Patrick'), '57': ('1sMdrffmr4S0A4EXDOXd', 'Joana'), '58': ('ztKVRvw89zjvli0JDeZR', 'Martin'),
        '59': ('gSZiss4v1BGsE1cTgoWF', 'Lola'), '60': ('IjzWbKYMxVKfZ9CP4TjX', 'Matthias')},
    10: {'news': ('MLFHn2hZ3zKifXrugl26', 'Hans-Peter Lorenz'), 'M': ('YblQpRGYaTWA8ahrJMOf', 'Alex'), 'gast': ('C12oi2vHZzgkiAkDfAdK', 'Alexis'),
         '56': ('H1RPikOCj3XUOKuTygkn', 'German Explainer'), '57': ('8TNORCp6eNHocastvLyb', 'Katrin'), '58': ('cllvQaMvj0ZKxH88HGEn', 'Gesa G. Tess'),
         '59': ('b07hJVVJyFDBHxFNr1Qb', 'Ithaka O.'), '60': ('R8LDlP0ElEBxjf7UfXNM', 'Aurel Rieger')},
    11: {'news': ('p3PXBllUMbQE3CpehWbA', 'Clara West'), 'M': ('yMouMDT5kvrfmH76gqc1', 'Nadine'), 'gast': ('oBxDyxCfcEVc2144Kxhs', 'Steffen Hartmann'),
         '56': ('tlyh3QkkGhMOYP1g9Yuq', 'Daniel'), '57': ('Hqyd3XBJktluPCob5vrJ', 'Thomas'), '58': ('t0Y4hGP9K8xPIGau5ZuH', 'Lina'),
         '59': ('eXhTUjcG8xueVRISdiBv', 'Tobias'), '60': ('6CS8keYmkwxkspesdyA7', 'Ramona')},
    12: {'news': ('z5BOyiMj15k5OugxHBej', 'Norbert News'), 'M': ('mZG4dFUFTQnJMVDT0YM7', 'Freddy Flow'), 'gast': ('nGISSznGHAgSTKaMXEPO', 'Agent Irene'),
         '56': ('p7FTKB9DAMyyHRrRupXc', 'Ole'), '57': ('iFSsEDGbm0FiEd2IVH4w', 'Mary K.'), '58': ('MTTjXkEpZepLTqO0xH0f', 'Marlena Lark'),
         '59': ('vYm4B0DErmDBF04R0grX', 'Konrad'), '60': ('43H9TfBpRZiNdzjX9Acg', 'Hans')},
}
# Geschrieben -> gesprochen (jede Ersetzung muss vorkommen)
SPRECH = {
    8: {'die 112 wählen': 'die Eins-Eins-Zwei wählen', '760.000': 'siebenhundertsechzigtausend', 'Ende 2028': 'Ende zweitausendachtundzwanzig', '48 neue': 'achtundvierzig neue',
        'egapark': 'Ega-Park', '14 bis 18 Grad': 'vierzehn bis achtzehn Grad', 'um 13 Uhr': 'um dreizehn Uhr', 'mit 38 Jahren': 'mit achtunddreißig Jahren', '15 Euro': 'fünfzehn Euro',
        'um 10 Uhr': 'um zehn Uhr', 'Aus 100 Kilogramm': 'Aus hundert Kilogramm', '65 Liter': 'fünfundsechzig Liter', 'ab 50 Kilogramm': 'ab fünfzig Kilogramm',
        'Dr. Rößler': 'Doktor Rößler', 'ab 20 Uhr': 'ab zwanzig Uhr', 'ab 14 Uhr': 'ab vierzehn Uhr', 'um 16 Uhr': 'um sechzehn Uhr'},
    9: {'um 17 Uhr': 'um siebzehn Uhr', 'Vaals': 'Fahls', '11.400': 'elftausendvierhundert', '19-jährige': 'neunzehnjährige', '6.200 Euro': 'sechstausendzweihundert Euro',
        '130 Euro': 'hundertdreißig Euro'},
    10: {'Ruess': 'Ruëss', '240 Euro': 'zweihundertvierzig Euro', '9.000': 'neuntausend', 'zwischen 14 und 18 Jahren': 'zwischen vierzehn und achtzehn Jahren',
         '82-jährige': 'zweiundachtzigjährige', 'mit 28 Jahren': 'mit achtundzwanzig Jahren', '2.300': 'zweitausenddreihundert',
         'mich ganz bewusst auf': 'mich, ganz bewusst, auf'},
    11: {'300.000 Euro': 'dreihunderttausend Euro', 'Mit 52 Jahren': 'Mit zweiundfünfzig Jahren', 'Jahr 1931': 'Jahr neunzehnhunderteinunddreißig', '4.000 Euro': 'viertausend Euro',
         '120 Musiktitel': 'hundertzwanzig Musiktitel', '24 Euro': 'vierundzwanzig Euro'},
    12: {'Kjell': 'Schell', '3.200': 'dreitausendzweihundert', '15.40 Uhr': 'fünfzehn Uhr vierzig', 'Jahr 1846': 'Jahr achtzehnhundertsechsundvierzig', 'TSV': 'T-S-V',
         '61 zu 68': 'einundsechzig zu achtundsechzig', 'Jahr 1865': 'Jahr achtzehnhundertfünfundsechzig', '13.45 Uhr': 'dreizehn Uhr fünfundvierzig',
         '16.20 Uhr': 'sechzehn Uhr zwanzig', '31. März': 'einunddreißigsten März'},
}
TON = {'8d56': '[cheerfully] ', '9d59': '[cheerfully] ', '11d58': '[cheerfully] '}   # Hinweis zur Sprechweise vor dem Text
ZAHL = {'56': 'sechsundfünfzig', '57': 'siebenundfünfzig', '58': 'achtundfünfzig', '59': 'neunundfünfzig', '60': 'sechzig'}


def quelle(n):
    for p in (f'hoertexte-{n}.json', f'../in-arbeit/hoertexte-{n}.json'):
        if os.path.exists(os.path.join(HERE, p)): return json.load(open(os.path.join(HERE, p), encoding='utf-8'))
    raise SystemExit(f'hoertexte-{n}.json fehlt')


def stellen(n):
    """[(Kennung, Rolle, gesprochener Text)] in der Reihenfolge der Aufnahme"""
    h = quelle(n); m = [x['text'] for x in h['teil1']]; assert len(m) == 8 and len(h['teil2']['turns']) == 29 and [x['no'] for x in h['teil3']] == list(ZAHL), n
    M = [m[0] + ' ' + m[1]] + m[2:6] + [m[6] + ' ' + m[7]]; mod = h['teil2']['speakers']['M']
    T = [(f'{n}m{i}', 'news', t) for i, t in enumerate(M, 1)]
    T += [(f'{n}t{i:02d}', 'M' if t['who'] == mod else 'gast', t['text']) for i, t in enumerate(h['teil2']['turns'], 1)]
    T += [(f'{n}n', 'ansage', ' [long pause] '.join(f"Nummer {ZAHL[x['no']]}. {x['situation'].rstrip(':')}." for x in h['teil3']))]
    T += [(f"{n}d{x['no']}", x['no'], x['text']) for x in h['teil3']]; offen = set(SPRECH[n]); R = []
    for k, r, t in T:
        for alt, neu in SPRECH[n].items():
            if alt in t: t = t.replace(alt, neu); offen.discard(alt)
        assert not any(c.isdigit() for c in t), (k, t); R.append((k, r, TON.get(k, '') + t))
    assert not offen, offen; assert [r for k, r, _ in R if '%dt' % n in k] == ['M', 'gast'] * 14 + ['M']; return R


def main():
    S = segmente(); neu = []
    for n in map(int, sys.argv[1:]):
        for k, rolle, t in stellen(n):
            v, name = ANSAGE if rolle == 'ansage' else STIMMEN[n][rolle]
            if k in S and S[k]['t'] == t and S[k]['v'] == v: continue
            S[k] = {'id': k, 'v': v, 'stimme': name, 't': t}; neu.append(k)
    sichern(S); print(len(neu), 'neue Stellen:', *neu); print(sum(len(S[k]['t']) for k in neu), 'Zeichen')


if __name__ == '__main__':
    main()
