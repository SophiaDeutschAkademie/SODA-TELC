#!/usr/bin/env python3
"""digital.html(telc Deutsch A2 디지털 시험 화면)을 data/mtN.json에서 만듭니다.

python3 digital-src/build-digital.py            # 이 앱 폴더의 digital.html을 다시 씁니다
python3 digital-src/build-digital.py --only 4,5 # 일부 Modelltest만 넣어 시험해 볼 때
"""
import argparse
import base64
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import audiolib  # noqa: E402

PAGES = {"loesung": 18, "muster": 19, "hoertexte": 21, "kommentar": 23}  # PDF 쪽(Lösungsschlüssel, Musterlösungen, Hörtexte, Kommentar)
HOEREN_MIN = 20  # 시험지와 음원의 안내: ca. 20 Minuten (음원 약 14분 + 답을 옮겨 쓰고 확인하는 시간)


def check_glyphs(font_path, text):
    """빠진 글자를 알립니다(다시 만들기: python3 digital-src/make-font.py PretendardVariable.ttf)."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return
    cmap = TTFont(font_path).getBestCmap()
    missing = sorted({c for c in text if ord(c) >= 0x20 and ord(c) not in cmap and not c.isspace()})
    if missing:
        print("Hinweis: Diese Zeichen fehlen in fonts/pretendard-soda.woff und erscheinen in der Systemschrift:", "".join(missing))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=os.path.dirname(HERE))
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    only = {int(x) for x in a.only.split(",") if x.strip()}
    tests = {}
    nums = sorted(int(re.search(r"mt(\d+)\.json$", f).group(1)) for f in glob.glob(os.path.join(HERE, "data", "mt*.json")))
    for n in nums:
        if only and n not in only:
            continue
        d = json.load(open(os.path.join(HERE, "data", f"mt{n}.json"), encoding="utf-8"))
        for k in ("index", "skript"):   # 목록 페이지용 제목과 듣기 대본은 시험 화면에 넣지 않습니다
            d.pop(k, None)
        d["schreiben"]["t1"].pop("notes", None)
        dur = audiolib.durations(n)
        d["audio"] = [{"src": audiolib.src(n, k), "dur": dur[k - 1]} for k in (1, 2, 3)]
        d["minutes"] = {"hoeren": max(HOEREN_MIN, int(-(-sum(dur) // 60)) + 3)}
        d["pdf"] = quote(f"telc A2 Modelltest {n}.pdf")
        d["pages"] = PAGES
        erk = f"telc A2 Modelltest {n} 해설.html"
        if os.path.exists(os.path.join(a.repo, erk)):
            d["erk"] = quote(erk)
        tests[str(n)] = d
    if not tests:
        sys.exit("keine Daten")
    build = dt.datetime.now().strftime("%Y%m%d%H%M")
    data = json.dumps({"build": build, "tests": tests}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    logo = base64.b64encode(open(os.path.join(HERE, "logo-small.png"), "rb").read()).decode()
    src = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    font_path = os.path.join(HERE, "fonts", "pretendard-soda.woff")
    font = base64.b64encode(open(font_path, "rb").read()).decode()
    check_glyphs(font_path, src + data)
    for ph in ("__EXAM_DATA__", "__LOGO_DATA_URI__", "__UI_FONT__"):
        if src.count(ph) != 1:
            sys.exit(f"Platzhalter {ph} kommt {src.count(ph)}x vor")
    html = src.replace("__EXAM_DATA__", data).replace("__LOGO_DATA_URI__", "data:image/png;base64," + logo).replace("__UI_FONT__", font)
    out = a.out or os.path.join(a.repo, "digital.html")
    open(out, "w", encoding="utf-8").write(html)
    # Lehrwerk 공통 다크 모드 스위치(tools/soda-theme.py)를 넣습니다
    theme = os.path.join(HERE, "..", "..", "tools", "soda-theme.py")
    if os.path.exists(theme):
        subprocess.run([sys.executable, theme, out, "--kind", "exam"], check=True)
    print(f"geschrieben: {out} ({len(html.encode('utf-8')) / 1024:.0f} KB), Modelltests: {', '.join(sorted(tests))}, build {build}")


if __name__ == "__main__":
    main()
