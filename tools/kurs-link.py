#!/usr/bin/env python3
"""모의고사 화면에 「이 시험 수업 보기」 링크를 넣습니다. 학원 홈페이지의 시험별 수업 안내(goethe.html, telc.html)로 이어집니다.

SODA-Goethe와 SODA-TELC가 같은 파일을 씁니다. TestDaF의 같은 링크는 SODA-Lehrwerk의 testdaf/digital-src(build-index.py, template.html)에 있습니다.

넣는 곳
  - 시작 페이지(저장소의 index.html): 맨 아래 「SODA Lehrwerk 목차로 돌아가기」와 같은 줄
  - 시험 목록(goethe-b1/index.html 등): 표지의 맨 아래 줄, 응시 방식의 안내 글 아래, Modelltest마다 페이퍼 · 디지털 화면의 맨 끝
  - 디지털 시험(digital.html): 결과 화면의 맨 아래 「디지털 시험 목록」과 같은 줄. 시험을 보는 동안에는 나오지 않습니다

실행 (저장소 어디서 실행해도 되고, 몇 번을 실행해도 결과가 같습니다)
  python3 tools/kurs-link.py           모든 화면
  python3 tools/kurs-link.py <파일>     그 파일 하나

soda-theme.py가 build-index.py와 build-digital.py 뒤에 이 도구를 부르므로 화면을 다시 만들어도 링크가 남습니다.
링크를 모두 빼려면 아래 AN을 False로 바꾸고 실행합니다.
누른 횟수는 접속 집계(GoatCounter)에 「kurs/goethe-b1」(목록), 「kurs/goethe-b1/ergebnis」(결과 화면)처럼 시험별로 남습니다.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AN = True
TEXT = "이 시험 수업 보기"
HOME = "https://www.sophiadeutsch.com/"

# 폴더(시작 페이지는 ""): 시험 이름
APPS = {
    "goethe-a2": "Goethe A2", "goethe-b1": "Goethe B1", "goethe-b2": "Goethe B2",
    "telc-a2": "telc A2", "telc-b1": "telc B1", "telc-b2": "telc B2", "telc-c1-hs": "telc C1 Hochschule",
}
MY = [a for a in APPS if os.path.isdir(os.path.join(ROOT, a))]
KIND = MY[0].split("-")[0]                                  # goethe 또는 telc
START = {"goethe": "Goethe-Zertifikat", "telc": "telc Deutsch"}[KIND]

# 화면마다 필요한 모양만 넣습니다: 시작 페이지, 목록, 시험 화면
CSS = {
    "start": """.kurs-r{float:right}
@media (max-width:620px){.kurs-r{float:none;display:flex;margin-top:14px}}
""",
    "liste": """.kurs{margin:16px 0 0;line-height:1.6}
.kurs a{display:inline-block;padding:11px 0;font-size:14px;font-weight:700;color:var(--navy);text-decoration:none}
.kurs a:hover{text-decoration:underline}
#cover .foot [data-kurs]{padding:12px 0;margin:-12px 0}
""",
    "exam": """.kurs-r{float:right}
""",
}
DRUCK = "@media print{[data-kurs]{display:none!important}}\n"
ENDE = """'<a class="back" href="index.html#digital">← 디지털 시험 목록</a></section></main></div>';
    app.innerHTML = h;
"""
BIND = "    if (window.goatcounter && window.goatcounter.bind_events) window.goatcounter.bind_events();   /* soda-kurs: 누른 횟수 집계 */\n"


def link(path, name, ort="", cls=""):
    """누르면 새 창으로 열리는 링크. 시험 화면의 스크립트 안에도 들어가므로 작은따옴표를 쓰지 않습니다."""
    return ('<a data-kurs%s href="%s%s.html" target="_blank" rel="noopener" aria-label="%s (%s, 소피아 독일어학원 홈페이지, 새 창)" '
            'data-goatcounter-click="kurs/%s" data-goatcounter-title="%s · %s%s">%s →</a>'
            % (' class="%s"' % cls if cls else "", HOME, KIND, TEXT, name, path, TEXT, name, ort, TEXT))


def once(s, old, new, what):
    if s.count(old) != 1:
        raise SystemExit("%s: 넣을 자리가 %d곳입니다(한 곳이어야 합니다)" % (what, s.count(old)))
    return s.replace(old, new)


def remove(s):
    s = re.sub(r'<style id="soda-kurs">.*?</style>\n', "", s, flags=re.S)
    s = re.sub(r'\n *<p class="kurs">.*?</p>', "", s)
    s = re.sub(r"<a data-kurs[ >].*?</a>", "", s)
    return s.replace(BIND, "")


def section(s, head, what):
    i = s.find(head)
    if i < 0:
        raise SystemExit("%s: %s 화면이 없습니다" % (what, head))
    return i, s.index("</section>", i)


def liste(s, app, path):
    name = APPS[app]
    p = '<p class="kurs">%s</p>' % link(app, name)
    # 표지: 맨 아래 줄 오른쪽
    i = s.index('<header class="page" id="cover">')
    j = s.index("</header>", i)
    k = s.rindex("</div>", i, j)
    if "<span>©" not in s[s.rindex('<div class="foot">', i, j):k]:
        raise SystemExit("%s: 표지의 맨 아래 줄을 찾지 못했습니다" % path)
    s = s[:k] + link(app, name) + s[k:]
    # 응시 방식: 안내 글 아래
    i, j = section(s, '<section class="page" id="mode"', path)
    s = s[:i] + once(s[i:j], '</p>\n  </div>\n  <div class="foot">', '</p>\n    %s\n  </div>\n  <div class="foot">' % p, path + " 응시 방식") + s[j:]
    # Modelltest마다: 내용(.main)의 맨 끝. .main을 닫는 </div> 바로 앞입니다
    for m in reversed(list(re.finditer(r'<section class="page mdt" id="[md]\d+"', s))):
        i, j = m.start(), s.index("</section>", m.start())
        k = s.rindex('<div class="foot">', i, j)
        e = len(s[:k].rstrip()) - len("</div>")
        if s[e:e + 6] != "</div>":
            raise SystemExit("%s: %s의 끝을 찾지 못했습니다" % (path, m.group(0)))
        s = s[:e] + "\n" + p + s[e:]
    return s


def patch(path):
    f = os.path.join(ROOT, path)
    old = open(f, encoding="utf-8").read()
    s = remove(old)
    app, _, fn = path.rpartition("/")
    if AN:
        if path == "index.html":
            art = "start"
            s = once(s, "목차로 돌아가기</a>\n</main>", "목차로 돌아가기</a>%s\n</main>" % link(KIND, START, cls="back kurs-r"), path)
        elif fn == "index.html":
            art = "liste"
            s = liste(s, app, path)
        else:
            art = "exam"
            a = "목록</a></section>"
            s = once(s, ENDE, ENDE.replace(a, a.replace("</section>", link(app + "/ergebnis", APPS[app], " · 결과 화면", "back kurs-r") + "</section>")) + BIND, path)
        i = s.rindex("</head>")
        d = s.find('<style id="soda-dark">')
        i = d if 0 <= d < i else i
        s = s[:i] + '<style id="soda-kurs">\n' + CSS[art] + DRUCK + "</style>\n" + s[i:]
    if s != old:
        open(f, "w", encoding="utf-8").write(s)
    return s != old


def main():
    alle = ["index.html"] + [a + "/" + f for a in MY for f in ("index.html", "digital.html")]
    if len(sys.argv) > 1:
        path = os.path.relpath(os.path.realpath(sys.argv[1]), os.path.realpath(ROOT)).replace(os.sep, "/")
        if path not in alle:                                # 시험 가이드처럼 이 링크를 두지 않는 화면
            return
        alle = [path]
    n = sum(patch(p) for p in alle)
    print("수업 안내 링크: 화면 %d개 가운데 %d개 바뀜" % (len(alle), n))


if __name__ == "__main__":
    main()
