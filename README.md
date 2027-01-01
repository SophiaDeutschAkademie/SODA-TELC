# SODA Modelltest · telc Deutsch

telc Deutsch A2, B1, B2, C1 Hochschule 모의고사(Modelltest)입니다. 페이퍼 시험(PDF, 듣기 MP3)과 디지털 시험 화면을 함께 제공합니다. Sophia Deutsch Akademie의 SODA Lehrwerk 목차에서 열립니다.

용량 한도(GitHub Pages 1 GB) 때문에 Goethe와 telc는 저장소를 나눴습니다. Goethe 모의고사는 `SODA-Goethe` 저장소에 있습니다. 2026.12.24부터 새 듣기 음원은 음원만 두는 저장소 `SODA-TELC-AUDIO`에 올립니다(지금은 telc A2 전체와 telc B1 9회부터, telc B2 8회부터, telc C1 Hochschule 9회부터). 그 전에 올린 음원은 각 앱 폴더에 그대로 있습니다.

| 폴더 | 내용 |
|---|---|
| `telc-a2/` | telc Deutsch A2(Start Deutsch 2), Modelltest 5개, 쓰기·말하기 시험 대비 가이드, 회차별 해설(`… 해설.html`). 듣기 음원은 `SODA-TELC-AUDIO` 저장소의 `telc-a2/`에 있습니다 |
| `telc-b1/` | telc Deutsch B1, Modelltest 10개, 쓰기·말하기 시험 대비 가이드. 9회부터 듣기 음원은 `SODA-TELC-AUDIO` 저장소의 `telc-b1/`에 있습니다 |
| `telc-b2/` | telc Deutsch B2, Modelltest 12개, 쓰기·말하기 시험 대비 가이드, Modelltest 1–5 작문 연습(`… 작문 연습.html`, B1 답안을 B2 표현으로 고쳐 쓰기). 8회부터 듣기 음원은 `SODA-TELC-AUDIO` 저장소의 `telc-b2/`에 있습니다 |
| `telc-c1-hs/` | telc Deutsch C1 Hochschule, Modelltest 20개(Mündlich는 PDF로만, 디지털 화면 없음), 쓰기·말하기 시험 대비 가이드, 회차별 해설(`… 해설.html`). 9회부터 듣기 음원은 `SODA-TELC-AUDIO` 저장소의 `telc-c1-hs/`에 있습니다 |
| `tools/` | 다크 모드 스위치와 「목차」 버튼을 넣는 `soda-theme.py`, 검색용 태그와 `sitemap.xml`을 만드는 `seo.py`, 「이 시험 수업 보기」 링크를 넣는 `kurs-link.py` |
| `assets/` | 시작 페이지의 로고와 한글 글꼴, 모든 화면이 부르는 독일어 글씨체(`schrift/`, 아래 「독일어 글씨체」), 학습 포탈 로그인 확인(`portal-login.js`) |
| `index.html` | 이 저장소의 시작 페이지 (네 앱 목록, Lehrwerk 목차로 가는 링크) |

## 웹 주소

Settings → Pages → Build and deployment에서 Source를 `Deploy from a branch`, Branch를 `main` / `/ (root)`로 지정합니다.

- 시작 페이지: https://sophiadeutschakademie.github.io/SODA-TELC/
- 각 앱: 위 주소 뒤에 폴더 이름을 붙입니다. 예) https://sophiadeutschakademie.github.io/SODA-TELC/telc-b1/
- Lehrwerk 목차: https://sophiadeutschakademie.github.io/SODA-Lehrwerk/#inhalt

`.nojekyll` 파일은 숨김 파일이라 폴더에서 안 보일 수 있어요. 지우지 마세요.

## 앱 폴더 구성

```
index.html       표지, 응시 방식, 페이퍼 목록, 디지털 목록, Modelltest별 페이지
digital.html     디지털 시험 화면
<시험> Modelltest N.pdf, N.k.mp3   문제지와 듣기 음원
digital-src/     digital.html과 index.html의 원본(데이터, 템플릿, 빌드 스크립트)
```

앱을 다시 만드는 방법과 새 Modelltest를 추가하는 방법은 각 앱 폴더의 `digital-src/README.md`에 있습니다.

## Modelltest 번호 표기 (2026.12.23)

번호는 화면, 해설, 작문 연습, PDF의 표지와 정답 쪽 · 머리줄, 음원 제목에서 모두 아라비아 숫자로 적습니다(Modelltest 4). 화면의 번호는 `data/mtN.json`의 `id`에서 나옵니다. 새 Modelltest를 올릴 때는 PDF 표지와 Lösungsschlüssel 쪽의 번호도 아라비아 숫자인지 확인합니다. telc 채점표의 기준 번호(I, II, III)와 문법 이름(Konjunktiv II, Partizip II)은 그대로 로마 숫자로 적습니다.

## 작업 중인 Modelltest (2026.12.24)

음원이 아직 없는 Modelltest는 목록에 「작업 중」으로만 보이고 열리지 않습니다. 목록에서는 링크가 없는 줄 `<div class="tocl soon" aria-disabled="true">`로 넣고, PDF와 데이터는 앱 폴더가 아니라 `digital-src/in-arbeit/`에 둡니다. 지금은 작업 중인 회차가 없습니다(telc B1 9·10회, telc B2 8–12회, telc C1 Hochschule 9–20회는 2026.12.25에 음원을 넣고 열었습니다). 여는 방법은 각 앱의 `digital-src/in-arbeit/README.md`에 있습니다.

## 링크 이름 (2026.12.24)

주소를 복사해 Teams나 카카오톡에 붙이면 나오는 글자(탭 제목)는 SODA-Lehrwerk의 모든 앱과 같은 형식 「이름 | SODA Modelltest」입니다. 규칙은 SODA-Lehrwerk README의 「링크 이름」에 있습니다.

| 화면 | 예 |
|---|---|
| 목록(`index.html`) | telc B1 모의고사 \| SODA Modelltest |
| 디지털 시험(`digital.html`) | telc B2 Modelltest 1 · Lesen \| SODA Modelltest |
| 해설, 작문 연습, 가이드 | telc B1 Modelltest 1 해설 \| SODA Modelltest |

`tools/soda-theme.py`의 `TITLE_JS`는 인쇄할 때만 `|`를 `·`로 바꿉니다. 인쇄 창은 탭 제목을 PDF 파일 이름으로 쓰는데, `|`는 파일 이름에 쓸 수 없어 밑줄이 되기 때문입니다.

## 검색 노출 (2026.12.25)

네이버, 구글, 빙에서 모의고사를 찾을 수 있게 하는 부분입니다. 예전에는 목록과 가이드에 「검색에서 빼기」 태그(noindex)가 있어서 검색에 나오지 않았습니다. 지금은 디지털 시험 화면(`digital.html`)만 뺍니다.

`tools/seo.py`가 시작 페이지, 목록(`index.html`), 시험 가이드, 해설, 작문 연습에 다음을 넣고, 저장소 맨 위에 `sitemap.xml`을 만듭니다.

- `<title>`: 검색 결과에 나오는 제목입니다. 예) telc B1 모의고사 10회 무료 · 문제지 PDF와 듣기 음원 | SODA Modelltest
- 설명, canonical 주소, 구조화 데이터(JSON-LD)
- 카카오톡 · Teams 미리보기: 제목은 위 「링크 이름」 그대로이고, 그림은 SODA-Lehrwerk의 `assets/og/`에 있습니다(SODA-Lehrwerk의 `tools/og.py`로 만듭니다).

페이지가 열리면 탭 제목이 링크 이름으로 바뀌므로, 주소를 복사해 붙였을 때 나오는 글자는 예전과 같습니다.

`build-index.py`, `build-guide.py`, `build-sprechen.py`, `erklaerung/build.py`, `schreibuebung/build.py`는 파일을 쓴 뒤 이 도구를 자동으로 부릅니다. 페이지를 손으로 고쳤거나 회차를 새로 열었을 때는 한 번 실행합니다. 모의고사 개수와 주제는 목록에서 읽습니다.

```
python3 tools/seo.py
```

`sitemap.xml`은 맨 위 저장소 `sophiadeutschakademie.github.io`의 GitHub 작업이 날마다 읽어 전체 사이트맵에 넣고, 새 주소를 검색엔진에 알립니다. 검색에서 다시 빼고 싶은 페이지나 폴더는 `tools/seo.py` 위쪽의 `NOINDEX`에 적고 실행합니다.

## 말하기 실전 연습 링크

telc A2 1~5회, telc B1 1~10회, telc B2 1~12회, telc C1 Hochschule 1~20회의 Sprechen(Mündlicher Ausdruck) 영역(페이퍼 페이지와 디지털 페이지 모두)에 「말하기 실전 연습」 줄이 있습니다. 누르면 SODA-Lehrwerk의 `sprechen/` 페이지가 새 탭으로 열리고, 그 시험이 맨 위에 놓인 로그인 화면이 보입니다. 소피아 독일어학원 자격증 대비반 수강생이 아이디와 비밀번호로 로그인해야 연습할 수 있습니다(2026-12-27부터. 여는 규칙은 말하기 서버 저장소 SODA-SPRECHEN-WORKER의 README). `build-index.py`로 `index.html`을 다시 만든 뒤에는 `python3 tools/add-sprechen-links.py`를 한 번 실행하십시오(이미 들어 있으면 건너뜁니다). 페이퍼 시험 페이지(`m1`, `m2` …)의 「풀이 PDF 제출하기」(PDF 업로드 → 선생님 메일, 수강생 전용 안내 포함)도 `index.html`에 들어 있습니다. `build-index.py`로 `index.html`을 다시 만든 뒤에는 `python3 tools/add-paper-submit.py`도 한 번 실행하십시오(이미 들어 있으면 건너뜁니다).

## 수업 안내 링크 (2027.01.01)

모의고사 화면의 「이 시험 수업 보기」를 누르면 학원 홈페이지의 telc 시험 수업 안내(https://www.sophiadeutsch.com/telc.html)가 새 창으로 열립니다. 화면마다 작은 글자 링크 하나만 둡니다.

| 화면 | 자리 |
|---|---|
| 시작 페이지(`index.html`) | 맨 아래 「SODA Lehrwerk 목차로 돌아가기」와 같은 줄 |
| 시험 목록(`telc-b1/index.html` 등) | 표지의 맨 아래 줄, 응시 방식의 안내 글 아래, Modelltest마다 페이퍼 · 디지털 화면의 맨 끝 |
| 디지털 시험(`digital.html`) | 결과 화면의 맨 아래 「디지털 시험 목록」과 같은 줄. 시험을 보는 동안에는 나오지 않습니다 |

- `tools/kurs-link.py`가 넣습니다. `build-index.py`, `build-digital.py`, `add-paper-submit.py`가 끝날 때 자동으로 부르므로 화면을 다시 만들어도 남습니다.
- 주소나 글자를 바꿀 때는 그 파일을 고치고 `python3 tools/kurs-link.py`를 한 번 실행합니다. 모두 빼려면 `AN`을 `False`로 바꾸고 실행합니다.
- 누른 횟수는 접속 집계(GoatCounter)에 시험별로 남습니다: `kurs/telc-b1`(목록), `kurs/telc-b1/ergebnis`(결과 화면), `kurs/telc`(시작 페이지).
- 시험 가이드, 해설, 작문 연습에는 이 링크가 없습니다. TestDaF의 같은 링크는 SODA-Lehrwerk의 `testdaf/digital-src/`에 있습니다.

## 같은 주소를 쓰는 저장 공간

학생의 답과 결과는 학생 브라우저에만 저장되고 앱마다 저장 이름이 다릅니다(`sodaTelcA2.v1.`, `sodaTelcB1.v1.`, `sodaTelcB2.v1.`, `sodaTelcC1HS.v1.`). 다크 모드 선택(`soda-theme`)은 Lehrwerk의 모든 앱이 함께 씁니다. Lehrwerk와 이 저장소는 같은 `sophiadeutschakademie.github.io` 주소 아래에 있어서 저장된 답과 다크 모드 선택이 그대로 이어집니다. 사용자 지정 도메인으로 바꾸면 이 연결이 끊어질 수 있어요.

## 학습 저장(다른 기기에서 이어 풀기)

학습 포탈에 로그인한 학생의 답과 결과는 서버에 저장되어, 다른 기기에서 포탈에 로그인하면 그대로 이어집니다. 목록 페이지(`index.html`)와 디지털 시험 화면(`digital.html`)이 `<meta charset>` 바로 뒤에서 `<script id="soda-sync" src="/SODA-LERNPORTAL/sync.js"></script>`를 불러옵니다. `tools/soda-theme.py`가 다크 모드 스위치와 함께 이 줄을 넣으므로, 파일을 다시 만들어도 빠지지 않습니다. 자세한 내용은 SODA-LERNPORTAL README의 「학습 기록 자동 저장」에 있습니다.

## 독일어 글씨체 (2026.12.26)

목록, 디지털 시험, 가이드, 해설, 작문 연습의 독일어 글씨체는 SODA-Lehrwerk의 모든 앱과 같은 SODA Deutsch입니다. Atkinson Hyperlegible Next를 고친 것으로, 대문자 I · 소문자 l · 숫자 1이 뚜렷하게 구분됩니다. 한글은 전과 같이 Pretendard이고, PDF는 바꾸지 않았습니다.

- 글꼴은 `assets/schrift/deutsch.css` 한 파일에 들어 있고, 모든 화면이 `<head>`에서 이 파일을 부릅니다. SODA-Lehrwerk의 `assets/schrift/deutsch.css`와 같은 파일입니다. 그쪽에서 글꼴을 다시 만들면(`tools/schrift.py`) 이 파일도 복사해 바꿉니다. 자세한 내용은 SODA-Lehrwerk README의 「독일어 글씨체」에 있습니다.
- 글꼴 이름은 CSS 변수의 맨 앞에 `"SODA Deutsch"`로 적혀 있습니다. 디지털 시험은 `digital-src/template.html`의 `--font`, 목록은 `index-style.css`, 가이드는 `guidelib.py`, 해설과 작문 연습은 `erklaerung/style.css`의 `--sans`입니다. 원본에 들어 있어서 화면을 다시 만들어도 유지됩니다.
- 새 화면을 손으로 만들면 `<head>`에 `<link rel="stylesheet" href="../assets/schrift/deutsch.css">`를 넣고 글꼴 이름 맨 앞에 `"SODA Deutsch"`를 적습니다.
- 해설과 작문 연습의 오프라인판(학생에게 파일로 주는 것)에는 글꼴이 파일 안에 들어갑니다.
- `digital-src/fonts/`의 Pretendard 조각은 한글에 씁니다. 조각에 없는 글자(제출 상자의 새 문구, 학생 이름 등)는 목록과 디지털 시험이 `<head>`에서 함께 부르는 `assets/pretendard.css`(Pretendard 전체)가 채웁니다(2026.12.27).
- **휴대폰에서 함께 고친 곳.** 새 글씨체를 확인하다 찾은 문제이고, 전부터 있었습니다. B1 · B2 · C1 Hochschule의 결과 화면에서 정답 표가 카드 밖으로 나가 오른쪽이 잘렸으므로, telc A2처럼 문제 아래에 내 답과 정답을 나란히 놓았습니다(`table.rv`, 560px 이하). 400px 이하에서는 아래쪽 단추와 탭의 여백을 줄여 「Übersicht」 단추가 「‹」 단추에 덮이지 않습니다. telc A2 목록은 360px 휴대폰에서 디지털 시험 설명이 화면 밖으로 나가던 것을 고쳤습니다.
- **확인(2026.12.26).** 디지털 시험은 네 앱의 모든 회차를 시작부터 결과 화면까지(화면 1,019개) 360 · 390 · 768 · 1280px 폭에서, 목록 · 가이드 · 해설 · 작문 연습은 360 · 390 · 1280px 폭에서 예전 화면과 견줬습니다. 옆으로 밀리는 화면과 새로 잘린 글은 없습니다. 리눅스의 크롬으로 본 것이고, 사파리 · 파이어폭스와 실제 휴대폰에서는 열어 보지 못했습니다.

## 다크 모드와 목차 버튼

`tools/soda-theme.py`가 모든 앱에 다크 모드 스위치를 넣고, 목록 페이지(`index.html`)에는 「목차」 버튼도 넣습니다. 버튼은 Lehrwerk 목차로 돌아가며, 주소는 `tools/soda-theme.py` 맨 위의 `LEHRWERK_TOC`에 있습니다. 각 앱의 `build-digital.py`와 `build-index.py`가 파일을 쓴 뒤 자동으로 부르고, 직접 쓸 때는 다음처럼 실행합니다. 몇 번을 실행해도 결과가 같습니다.

```
python3 tools/soda-theme.py telc-b1/index.html --kind index
```

## 선생님께 제출하기

디지털 시험 결과 화면의 「선생님께 제출하기」는 소피아 독일어학원 수강생 전용입니다. 필기 결과와, 같은 브라우저에서 한 말하기 실전 연습 기록을 한 통으로 Google Apps Script 웹 앱에 보내고, 웹 앱이 선생님 메일로 전달합니다. 말하기 기록에서 무엇을 넣을지는 `/SODA-Lehrwerk/assets/sprechen-mdt.js`가 정합니다(2026.12.27): 전에 한 연습도 말하기 앱에 로그인하지 않고 들어가고, 한 번 보낸 기록은 다시 보내지 않습니다. 자세한 내용은 SODA-Lehrwerk README의 「Modelltest 제출과 말하기 기록」에 있습니다. 스크립트와 설정 방법은 SODA-Goethe 저장소의 `tools/제출 받기/`에 있고, 이 저장소의 시험 화면도 같은 웹 앱 주소를 씁니다. 주소는 `python3 tools/set-submit-url.py "<웹 앱 URL>"`로 한 번에 넣습니다. telc B2 작문 연습(`telc-b2/telc B2 Modelltest N 작문 연습.html`)의 「선생님께 제출하기」도 같은 주소로 보냅니다. 학습 기록 형식(`app: 'lehrwerk'`)이라 메일 제목은 「[SODA 학습 기록] telc B2 Modelltest N 작문 연습 · 이름」이고, `set-submit-url.py`가 이 페이지들의 주소도 함께 바꿉니다. 새 앱 폴더에는 `python3 tools/add-submit.py <폴더>`로 기능을 넣습니다(지금 template.html에는 이미 들어 있습니다).

디지털 시험은 끝나면(Abgeben을 누르거나 시간이 다 되면) 결과가 선생님께 자동으로 제출됩니다. 학습 포탈에 로그인하지 않은 브라우저에서는 자동 제출하지 않고 안내만 보입니다. 결과 화면의 「선생님께 제출하기」는 로그인한 뒤 제출하거나 Hören Teil 3 ✓/✗를 바꾼 뒤 다시 제출하는 용도입니다(telc A2는 Hören Teil 1과 Schreiben Teil 1의 ✓/✗). 새 앱 폴더에는 `python3 tools/add-auto-submit.py <폴더>`로 넣습니다(add-submit.py 다음에 실행).

### 학습 포탈 로그인 (2026.11.30)

모든 제출 버튼(디지털 시험 결과 화면, 시험 종료 때의 자동 제출, 페이퍼 시험 「풀이 PDF 제출하기」, 작문 연습)은 학습 포탈(`SODA-LERNPORTAL`)에 로그인한 브라우저에서만 동작하고, 보내는 이름은 학습 포탈 아이디입니다. 이름 칸은 없앴고, 그 자리에 「학습 포탈에 로그인해야 보낼 수 있습니다. 학습 포탈에서 로그인」 또는 「제출 이름 ○○」 줄이 나옵니다. 디지털 시험 시작 화면의 이름 칸에는 로그인했을 때 포탈 아이디가 들어가고 고칠 수 없습니다.

- 로그인 확인은 `assets/portal-login.js`가 합니다. SODA-Lehrwerk의 `assets/portal-login.js`와 같은 파일이며, 고칠 때는 SODA-Lehrwerk README 「선생님께 제출하기와 학습 포탈 로그인」을 보고 세 저장소의 파일을 함께 바꾸고 `?v=` 값을 올립니다.
- 각 페이지는 `<head>` 끝의 `<script id="soda-portal-login" src="../assets/portal-login.js?v=…">`로 불러옵니다. 디지털 시험은 `digital-src/template.html`, 작문 연습은 `digital-src/schreibuebung/build.py`와 `app.js`, 페이퍼 제출은 `tools/add-paper-submit.py`에 들어 있어 다시 만들어도 유지됩니다.
