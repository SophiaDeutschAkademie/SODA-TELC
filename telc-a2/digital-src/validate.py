#!/usr/bin/env python3
"""digital-src/data/mtN.json(telc Deutsch A2) 검사.

python3 digital-src/validate.py            # 모든 회차
python3 digital-src/validate.py 1 3        # 회차를 골라서

1. 형식(SCHEMA.md): 문항 번호, 정답 글자, 보기 a/b/c, 광고 a–h, 그림 파일, 신청서 빈칸 다섯 개
2. 정답: PDF 18쪽 Lösungsschlüssel과 비교
3. 글: JSON의 지문·문항·대본이 PDF의 글(2–16쪽, 21–22쪽)에 있는지 단어 단위로 비교
4. 문항 규칙: 라디오 문항의 정답이 가장 긴 보기인지, 남는 보기와 광고가 세 개인지, x가 하나인지
오류가 있으면 종료 코드 1로 끝납니다.
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
errors = []


def err(n, *m):
    errors.append(f"MT{n}: " + " ".join(str(x) for x in m))


def pdf(n, a, b, *opt):
    return subprocess.run(["pdftotext", *opt, "-f", str(a), "-l", str(b), os.path.join(APP, f"telc A2 Modelltest {n}.pdf"), "-"],
                          capture_output=True, text=True, check=True).stdout


def norm(s):
    s = s.replace("\u00ad", "").replace("\u2011", "-").replace("’", "'")
    return re.findall(r"[0-9A-Za-zÄÖÜäöüßéóćšíáőűăâçñ]+", s)


def flat(o):
    if isinstance(o, str):
        if not o.startswith("img/"):
            yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("image", "imageAlt", "photo", "accept", "answer", "look", "form", "paper", "rubric", "kind"):
                yield from flat(v)
    elif isinstance(o, list):
        for v in o:
            yield from flat(v)


def nos(n, items, want, where):
    got = [i["no"] for i in items]
    if got != [str(x) for x in want]:
        err(n, where, "번호", got)


def check(n):
    d = json.load(open(os.path.join(HERE, "data", f"mt{n}.json"), encoding="utf-8"))
    if d["id"] != n:
        err(n, "id", d["id"])
    H, L, S = d["hoeren"], d["lesen"], d["schreiben"]
    nos(n, H["t1"]["items"], range(1, 6), "Hören 1"); nos(n, H["t2"]["items"], range(6, 11), "Hören 2"); nos(n, H["t3"]["items"], range(11, 16), "Hören 3")
    nos(n, L["t1"]["items"], range(1, 6), "Lesen 1"); nos(n, L["t2"]["items"], range(6, 11), "Lesen 2"); nos(n, L["t3"]["items"], range(11, 16), "Lesen 3")
    for i in H["t1"]["items"]:
        if not i["accept"] or not i["head"] or not i["pre"]:
            err(n, "Hören 1", i["no"], "메모 또는 accept 없음")
    for t, name in ((H["t2"], "Hören 2"), (L["t1"], "Lesen 1")):
        for i in t["items"] + [t["example"]]:
            if sorted(i["options"]) != ["a", "b", "c"] or i["answer"] not in "abc":
                err(n, name, i["no"], "보기 또는 정답")
    for i in H["t2"]["items"]:
        lang = {k: len(v) for k, v in i["options"].items()}
        if lang[i["answer"]] == max(lang.values()) and list(lang.values()).count(max(lang.values())) == 1:
            err(n, "Hören 2", i["no"], "정답이 가장 긴 보기")
    if sorted(H["t3"]["options"]) != list("abcdefghi"):
        err(n, "Hören 3 보기", sorted(H["t3"]["options"]))
    used = [i["answer"] for i in H["t3"]["items"]] + [H["t3"]["example"]["answer"]]
    if len(set(used)) != 6:
        err(n, "Hören 3 정답이 겹침", used)
    for i in L["t2"]["items"] + [L["t2"]["example"]]:
        if i["answer"] not in ("R", "F"):
            err(n, "Lesen 2", i["no"], i["answer"])
    ads = [a["letter"] for a in L["t3"]["ads"]]
    ans = [i["answer"] for i in L["t3"]["items"]]
    if ads != list("abcdefgh"):
        err(n, "Lesen 3 광고", ads)
    if ans.count("x") != 1 or len(set(ans + [L["t3"]["example"]["answer"]])) != 6:
        err(n, "Lesen 3 정답", ans)
    gaps = [f["no"] for f in S["t1"]["form"]["fields"] if f.get("no") and f["no"] != "0"]
    if gaps != ["1", "2", "3", "4", "5"]:
        err(n, "Schreiben 1 빈칸", gaps)
    if len(S["t2"]["points"]) != 4 or len(S["t2"]["instruction"]) != 3:
        err(n, "Schreiben 2 항목")
    imgs = [L["t2"]["image"], S["t1"]["docs"]["photo"]] + [a["image"] for a in L["t3"]["ads"]]
    for p in imgs:
        if p and not os.path.exists(os.path.join(APP, p)):
            err(n, "그림 없음", p)
    # 정답을 PDF 18쪽과 비교
    key = re.sub(r"[ \t]+", " ", pdf(n, 18, 18, "-layout"))
    for t in (H["t2"], H["t3"], L["t1"], L["t3"]):
        for i in t["items"]:
            if not re.search(rf"(?<!\d){i['no']} {i['answer']}(?![A-Za-zäöü0-9])", key):
                err(n, "Lösungsschlüssel", i["no"], i["answer"])
    for i in L["t2"]["items"]:
        if not re.search(rf"(?<!\d){i['no']} {'[+]' if i['answer'] == 'R' else '–'}", key):
            err(n, "Lösungsschlüssel Lesen 2", i["no"])
    kw = set(norm(key))
    for i in H["t1"]["items"]:
        if not set(norm(i["answer"])) <= kw:
            err(n, "Lösungsschlüssel Hören 1", i["no"], i["answer"])
    # 글을 PDF와 비교(줄 끝에서 나뉜 단어는 이어 붙이고, 대문자로만 찍힌 제목 때문에 대소문자는 보지 않음)
    raw = pdf(n, 2, 16) + pdf(n, 21, 22)
    have = {w.lower() for s in (raw, re.sub(r"[-\u00ad\u2010]\n\s*", "", raw)) for w in norm(s)}
    mine = [H, L, {k: v for k, v in S["t1"].items() if k != "notes"}, S["t2"]["lead"], S["t2"]["points"], d["skript"]]
    dicht = re.sub(r"\s+", "", raw).lower()   # 글자 사이를 벌려 찍은 제목(예: 사원증 이름)
    miss = sorted({w for s in flat(mine) for w in norm(s) if len(w) > 1 and w.lower() not in have and not (len(w) > 6 and w.lower() in dicht)})
    if miss:
        err(n, "PDF에 없는 단어", miss[:20])


nums = [int(x) for x in sys.argv[1:]] or sorted(int(re.search(r"mt(\d+)", f).group(1)) for f in glob.glob(os.path.join(HERE, "data", "mt*.json")))
for n in nums:
    k = len(errors)
    check(n)
    print(f"Modelltest {n}:", "OK" if len(errors) == k else f"{len(errors) - k}개 확인 필요")
for m in errors:
    print("  ", m)
sys.exit(1 if errors else 0)
