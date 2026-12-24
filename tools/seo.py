#!/usr/bin/env python3
"""SODA Modelltest 검색 노출 도구 (SODA-Goethe와 SODA-TELC가 같은 파일을 씁니다).

하는 일
  1. 시작 페이지, 시험 목록(index.html), 시험 가이드, 회차별 해설, 작문 연습에 검색용 태그를 넣습니다.
     <title>(검색 결과에 나오는 제목), 설명, canonical 주소, 카카오톡 · Teams 미리보기(og 태그와 큰 그림), 구조화 데이터(JSON-LD)
     링크 이름(「Goethe B1 모의고사 | SODA Modelltest」)은 그대로 둡니다. og:title에 넣고, 페이지가 열리면 탭 제목으로 씁니다.
  2. 저장소 맨 위에 sitemap.xml을 만듭니다.
     맨 위 저장소 sophiadeutschakademie.github.io의 GitHub 작업이 날마다 이 파일을 읽어 전체 사이트맵을 만들고, 새 주소를 검색엔진에 알립니다.

digital.html(시험 화면)은 검색에서 뺍니다. 그 태그(noindex)는 digital-src/template.html에 있습니다.

실행 (저장소 어디서 실행해도 되고, 몇 번을 실행해도 결과가 같습니다)
  python3 tools/seo.py            모든 페이지와 sitemap.xml
  python3 tools/seo.py <파일>      그 페이지 하나와 sitemap.xml

build-index.py와 guidelib.py는 soda-theme.py를 거쳐, erklaerung/build.py와 schreibuebung/build.py는 직접 이 도구를 부릅니다.
새 회차나 새 레벨은 폴더 안의 파일 이름을 보고 저절로 들어갑니다. 레벨을 더할 때만 아래 LEVELS에 한 줄을 적습니다.
"""
import datetime
import glob
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "https://sophiadeutschakademie.github.io/"
LEHRWERK = HOST + "SODA-Lehrwerk/"
SITE_NAME = "SODA Lehrwerk · 소피아 독일어학원"

# 폴더: 링크에 쓰는 이름, 검색 제목에 쓰는 이름, 시험의 정식 이름, 설명에 쓰는 이름, 레벨
LEVELS = {
    "goethe-a2": ("Goethe A2", "괴테 A2", "Goethe-Zertifikat A2", "괴테 A2(Goethe-Zertifikat A2)", "A2"),
    "goethe-b1": ("Goethe B1", "괴테 B1", "Goethe-Zertifikat B1", "괴테 B1(Goethe-Zertifikat B1)", "B1"),
    "goethe-b2": ("Goethe B2", "괴테 B2", "Goethe-Zertifikat B2", "괴테 B2(Goethe-Zertifikat B2)", "B2"),
    "telc-a2": ("telc A2", "telc A2", "telc Deutsch A2", "telc A2(텔크, telc Deutsch A2)", "A2"),
    "telc-b1": ("telc B1", "telc B1", "telc Deutsch B1", "telc B1(텔크, telc Deutsch B1)", "B1"),
    "telc-b2": ("telc B2", "telc B2", "telc Deutsch B2", "telc B2(텔크, telc Deutsch B2)", "B2"),
    "telc-c1-hs": ("telc C1 Hochschule", "telc C1 Hochschule", "telc Deutsch C1 Hochschule", "telc C1 HS(텔크, telc Deutsch C1 Hochschule)", "C1"),
}
# 저장소의 시작 페이지: 주소에 쓰는 저장소 이름, 링크 이름, 검색 제목, 설명, 미리보기 그림
STARTS = {
    "goethe": ("SODA-Goethe", "Goethe-Zertifikat 모의고사 | SODA Modelltest", "괴테 독일어 시험 모의고사 무료 (Goethe-Zertifikat {lv}) | SODA Modelltest",
               "괴테 독일어 시험(Goethe-Zertifikat) {lv} 모의고사 {n}회를 무료로 풀 수 있습니다. 문제지 PDF와 듣기 음원, 컴퓨터로 푸는 디지털 시험, 정답 해설, 쓰기 · 말하기 시험 가이드가 있습니다.", "goethe"),
    "telc": ("SODA-TELC", "telc Deutsch 모의고사 | SODA Modelltest", "telc 독일어 시험 모의고사 무료 (telc Deutsch {lv}) | SODA Modelltest",
             "telc 독일어 시험(텔크, telc Deutsch) {lv} 모의고사 {n}회를 무료로 풀 수 있습니다. 문제지 PDF와 듣기 음원, 컴퓨터로 푸는 디지털 시험, 정답 해설, 쓰기 · 말하기 시험 가이드가 있습니다.", "telc"),
}
# 검색에서 뺄 페이지. 파일이면 "goethe-b1/sprechen-guide.html", 폴더 전체면 "goethe-b1/"처럼 적고 이 도구를 실행합니다
NOINDEX = []
ORG = {"@type": "Organization", "@id": "https://www.sophiadeutsch.com/#organization", "name": "Sophia Deutsch Akademie",
       "alternateName": "소피아 독일어학원", "url": "https://www.sophiadeutsch.com/",
       "logo": {"@type": "ImageObject", "url": LEHRWERK + "assets/icons/icon-512.png"}}

BEGIN = "<!-- seo:begin (tools/seo.py에서 만듦, 직접 고치지 마세요) -->"
END = "<!-- seo:end -->"
BLOCK_RE = re.compile(r"\n?<!-- seo:begin[^>]*-->.*?<!-- seo:end -->", re.S)
# 검색 제목은 검색엔진에만 쓰고, 탭에는 링크 이름을 보여 줍니다(주소를 Teams 같은 곳에 붙이면 탭 제목이 링크 글자로 나옵니다)
NAME_JS = ("<script id=\"soda-name\">(function(d){var m=d.querySelector('meta[property=\"og:title\"]');if(m)d.title=m.content})(document)</script>")

KIND = "goethe" if glob.glob(os.path.join(ROOT, "goethe-*")) else "telc"
SITE = HOST + STARTS[KIND][0] + "/"
MY = [lv for lv in LEVELS if os.path.isdir(os.path.join(ROOT, lv))]


def esc(s):
    return html.escape(s, quote=True)


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def read(path):
    return open(os.path.join(ROOT, path), encoding="utf-8").read()


def url_of(path):
    return SITE + quote(path[:-len("index.html")] if path.endswith("index.html") else path)


_ROWS = {}


def tests(lv):
    """목록에서 열려 있는 Modelltest: {번호: 주제}. 「작업 중」인 줄은 링크가 없어서 빠집니다."""
    if lv not in _ROWS:
        rows = re.findall(r'<a class="tocl" href="#(\d+)">.*?<span class="ds"[^>]*>(.*?)</span>', read(lv + "/index.html"), re.S)
        _ROWS[lv] = {int(n): text(t) for n, t in rows}
        if not _ROWS[lv]:
            raise SystemExit("%s/index.html: 목록에서 Modelltest를 찾지 못했습니다" % lv)
    return _ROWS[lv]


def lead(path):
    m = re.search(r'<p class="lead">(.*?)</p>', read(path), re.S)
    if not m:
        raise SystemExit("%s: 머리글(.lead)이 없습니다" % path)
    return text(m.group(1))


def info(path):
    """페이지 하나의 링크 이름, 검색 제목, 설명, 미리보기 그림, 종류, 위치(빵 부스러기), 사이트맵 순위. 모르는 파일이면 None"""
    if path == "index.html":
        _, name, title, desc, img = STARTS[KIND]
        lvs = [LEVELS[lv][0].split(" ", 1)[1] for lv in MY]
        lv = " · ".join(lvs)
        return name, title.format(lv=lv), desc.format(lv=lv, n=sum(len(tests(x)) for x in MY)), img, "모의고사", [], "0.8"
    lv, _, fn = path.partition("/")
    if lv not in LEVELS or "/" in fn:
        return None
    nm, ko, exam, full, _ = LEVELS[lv]
    up = [(STARTS[KIND][1].split(" | ")[0], SITE)]
    if fn == "index.html":
        n = len(tests(lv))
        return ("%s 모의고사 | SODA Modelltest" % nm,
                "%s 모의고사 %d회 무료%s | SODA Modelltest" % (ko, n, " (%s)" % exam if KIND == "goethe" else " · 문제지 PDF와 듣기 음원"),
                "%s 시험 형식으로 소피아 독일어학원이 만든 모의고사 %d회입니다. 문제지 PDF와 듣기 음원, 컴퓨터로 푸는 디지털 시험, 정답 해설, 쓰기 · 말하기 시험 가이드를 무료로 볼 수 있습니다." % (full, n),
                lv, "모의고사", up, "0.9")
    up.append(("%s 모의고사" % nm, url_of(lv + "/index.html")))
    if fn == "schreiben-guide.html":
        return ("%s Schreiben · 쓰기 시험 대비 가이드 | SODA Modelltest" % nm, "%s 쓰기 시험(Schreiben) 가이드: 채점 기준과 모범 답안 | SODA Modelltest" % ko,
                "%s 쓰기 시험 대비 가이드입니다. %s" % (full, lead(path)), lv, "시험 가이드", up, "0.8")
    if fn == "sprechen-guide.html":
        ld = lead(path)
        return ("%s Sprechen · 말하기 시험 대비 가이드 | SODA Modelltest" % nm,
                "%s 말하기 시험(Sprechen) 가이드: 채점 기준과 %s | SODA Modelltest" % (ko, "모범 대화" if "대화" in ld else "발표 · 토론 예시"),
                "%s 말하기 시험 대비 가이드입니다. %s" % (full, ld), lv, "시험 가이드", up, "0.8")
    m = re.fullmatch(r".+ Modelltest (\d+) (해설|작문 연습)\.html", fn)
    if not m:
        return None
    n = int(m.group(1))
    if n not in tests(lv):
        return None
    name = "%s Modelltest %d %s | SODA Modelltest" % (nm, n, m.group(2))
    if m.group(2) == "해설":
        ld = lead(path)
        return (name, "%s 모의고사 %d회 해설: 문항별 정답과 풀이 | SODA Modelltest" % (ko, n),
                "%s 모의고사 %d회 해설입니다. %s을 한국어로 설명합니다. 주제: %s" % (full, n, ld, tests(lv)[n]), lv, "해설", up, "0.7")
    von, zu = re.search(r"([ABC]\d) 수준의 답안을 주어진 ([ABC]\d) 표현", lead(path)).groups()
    auf = [re.sub(r"^(.+?): (.+)$", r"\1(\2)", text(re.sub(r"<small>.*?</small>", "", h, flags=re.S))) for h in re.findall(r"<h2>(<small>Aufgabe.*?)</h2>", read(path), re.S)]
    return (name, "%s 쓰기 연습 %d회: %s 답안을 %s 표현으로 고쳐 쓰기 | SODA Modelltest" % (ko, n, von, zu),
            "%s 쓰기 시험 연습입니다. %s 수준의 답안을 주어진 %s 표현으로 고쳐 쓰고 예시와 비교합니다. 과제: %s" % (full, von, zu, " · ".join(auf)), lv, "쓰기 연습", up, "0.6")


def hidden(path):
    return any(path == x or (x.endswith("/") and path.startswith(x)) for x in NOINDEX)


def pages():
    out = ["index.html"]
    for lv in MY:
        fs = [unicodedata.normalize("NFC", f) for f in os.listdir(os.path.join(ROOT, lv)) if f.endswith(".html")]
        num = lambda f: int((re.search(r"Modelltest (\d+)", f) or [0, 0])[1])
        order = {"index.html": 0, "schreiben-guide.html": 1, "sprechen-guide.html": 2}
        out += [lv + "/" + f for f in sorted(fs, key=lambda f: (order.get(f, 3), "작문" in f, num(f), f))]
    return [p for p in out if info(p)]


def tag(path):
    name, title, desc, img, art, up, _ = info(path)
    s = read(path)
    new = BLOCK_RE.sub("", s)
    old = re.search(r"<title>([^<]*)</title>", new)
    ogt = re.search(r'<meta property="og:title" content="([^"]*)">', s)
    now = html.unescape((ogt or old).group(1)) if old else ""
    if now != name:
        raise SystemExit("%s: 링크 이름이 「%s」인데 「%s」이어야 합니다. 빌드 스크립트의 <title>과 README 「링크 이름」을 확인하세요" % (path, now, name))
    u = url_of(path)
    pic = LEHRWERK + "assets/og/%s.jpg" % img
    crumbs = [("SODA Lehrwerk", LEHRWERK)] + up + [(name.split(" | ")[0], u)]
    res = {"@type": "LearningResource", "@id": u + "#lernmaterial", "name": name.split(" | ")[0], "headline": title.split(" | ")[0], "description": desc, "url": u,
           "learningResourceType": art, "inLanguage": ["ko", "de"], "isAccessibleForFree": True, "image": pic, "publisher": ORG,
           "isPartOf": {"@type": "WebSite", "name": "SODA Lehrwerk", "url": LEHRWERK}, "about": {"@type": "Thing", "name": "독일어"}}
    if "/" in path:
        lv = path.split("/")[0]
        res["educationalLevel"] = LEVELS[lv][4]
        res["teaches"] = LEVELS[lv][2]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": x} for i, (n, x) in enumerate(crumbs)]}, res]},
        ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    block = "\n".join([
        BEGIN] + (['<meta name="robots" content="noindex">'] if hidden(path) else []) + [
        '<meta name="description" content="%s">' % esc(desc),
        '<link rel="canonical" href="%s">' % u,
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="%s">' % esc(SITE_NAME),
        '<meta property="og:locale" content="ko_KR">',
        '<meta property="og:title" content="%s">' % esc(name),
        '<meta property="og:description" content="%s">' % esc(desc),
        '<meta property="og:url" content="%s">' % u,
        '<meta property="og:image" content="%s">' % pic,
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<script type="application/ld+json">%s</script>' % ld,
        NAME_JS,
        END])
    new = re.sub(r'<meta name="robots" content="noindex,nofollow">\n?', "", new, count=1)
    # <title> 바로 뒤에는 soda-theme.py의 인쇄용 스크립트(soda-title)가 있으므로 그 뒤에 넣습니다
    m = re.search(r'<title>[^<]*</title>(\s*<script id="soda-title">.*?</script>)?', new, re.S)
    new = new[:m.start()] + "<title>%s</title>" % esc(title) + (m.group(1) or "") + "\n" + block + new[m.end():]
    if new != s:
        open(os.path.join(ROOT, path), "w", encoding="utf-8").write(new)
    return new != s


def _git(*args):
    try:
        return subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off"] + list(args), capture_output=True, text=True).stdout
    except OSError:
        return ""


def sitemap():
    ps = [p for p in pages() if not hidden(p)]
    changed = _git("status", "--porcelain", "-z").replace("\0", "\n")
    shallow = _git("rev-parse", "--is-shallow-repository").strip() != "false"
    old = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", _git("show", "HEAD:sitemap.xml")))
    today = datetime.date.today().isoformat()

    def day(p):
        if unicodedata.normalize("NFC", p) in unicodedata.normalize("NFC", changed):
            return today                     # 고친 뒤 아직 커밋하지 않은 파일
        if shallow and url_of(p) in old:
            return old[url_of(p)]            # 얕은 복제에서는 git log의 날짜가 맞지 않아서, 올라가 있는 날짜를 그대로 둡니다
        return _git("log", "-1", "--format=%cs", "--", p).strip() or today
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += ["  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>" % (url_of(p), day(p), info(p)[6]) for p in ps]
    xml.append("</urlset>\n")
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(xml))
    return len(ps)


def main():
    if len(sys.argv) > 1:
        path = unicodedata.normalize("NFC", os.path.relpath(os.path.realpath(sys.argv[1]), os.path.realpath(ROOT))).replace(os.sep, "/")
        if path.startswith("..") or not info(path):
            print("검색용 태그: 건너뜀(이 저장소의 목록 · 가이드 · 해설 · 작문 연습이 아님) %s" % sys.argv[1])
            return
        tag(path)
        print("검색용 태그: %s, sitemap.xml 주소 %d개" % (path, sitemap()))
        return
    n = sum(tag(p) for p in pages())
    print("검색용 태그: 페이지 %d개 가운데 %d개 바뀜, sitemap.xml 주소 %d개" % (len(pages()), n, sitemap()))


if __name__ == "__main__":
    main()
