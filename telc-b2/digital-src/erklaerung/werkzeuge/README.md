# werkzeuge (telc B2 해설과 말하기 실전 연습)

Modelltest 8–12의 해설과 말하기 실전 연습 과제를 만들 때 쓴 초안 형식과 점검 도구입니다. 새 회차에도 이대로 씁니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `zeig.py` | 원문(지문, 문항, 정답, Kommentar, 대본, 쓰기 과제와 모범 답안, 말하기)을 짧게 보여 줍니다 |
| `wandeln.py` | 초안 `N.txt`를 `erkN_lesen.py`, `erkN_hoeren.py`로 바꿉니다 |
| `pruef.py` | 숫자, 부정, 조사, 괄호, 독일어 낱말의 자리, 제목 문장, R/F를 살펴봅니다 |
| `neu.py` | 저장소에 한 번도 나오지 않은 한국어 낱말을 보여 줍니다(오타 찾기) |
| `seiten.py` | 해설 페이지를 1280 · 390 · 320 px 화면에서 확인합니다(Playwright 필요) |
| `sprechen.py` | 말하기 실전 연습(SODA-Lehrwerk `sprechen/index.html`)에 새 회차의 과제를 넣습니다 |

## 해설을 만드는 순서

1. `python3 zeig.py N l1 l2 l3 sb h1 h2 h3 s p`로 원문을 봅니다. 말하기 모범 예시(PDF 23쪽)는 두 단이라 Teil 3 앞부분이 빠질 때가 있습니다. 그때는 `pdftotext -layout -f 23 -l 23`으로 다시 봅니다.
2. 초안 `N.txt`를 씁니다(아래 형식). 한 회차가 약 6만 바이트입니다. 읽기 · Sprachbausteine · 뉴스까지 먼저 쓰고 `python3 wandeln.py 초안폴더 N l`로 확인한 뒤 나머지를 씁니다.
3. `python3 wandeln.py 초안폴더 N`을 실행합니다. 정답, 인용, 문단 수, 요점 수가 원문과 다르면 멈춥니다.
4. `python3 pruef.py N`에서 나온 곳은 읽고 판단합니다. 변화형을 기본형으로 적은 것(sich anfühlen), 뜻이 부정인 번역(엉뚱한, 말없이)은 정상입니다. 8–12회는 이런 정상인 곳만 남아 있습니다.
5. `python3 neu.py 초안폴더 N -r ../SODA-Lehrwerk`로 새 낱말을 읽고 오타를 찾습니다.
6. 직접 쓴 독일어 문장(`p:`의 예문, `-a:`와 `x:` 안의 예문)을 모아 다시 읽습니다. 나머지 독일어는 시험지에서 그대로 옮긴 것이라 도구가 확인합니다.
7. `../README.md`의 명령으로 HTML을 만들고, `telc-b2/index.html`의 Lösungsschlüssel 버튼 앞에 「해설」 버튼을 넣습니다. 저장소 맨 위에서 `python3 tools/seo.py`를 실행합니다.
8. `python3 seiten.py N`: 칸은 회차마다 60개(함정 15, 어휘 10, 푸는 요령 8 포함)이고, 화면보다 넓은 곳과 오류가 없어야 합니다.

## 말하기 실전 연습에 새 회차를 넣는 순서

1. 서버 저장소 `soda-sprechen-worker`의 `worker.js` `EXAM_MAP`에 `"telc-b2-N":{"access":"B2","teile":3}`을 더해 `main`에 올립니다. Cloudflare가 자동으로 배포합니다. **이 단계가 먼저입니다.** 페이지가 먼저 올라가면 학생이 과제를 골라도 대화가 시작되지 않습니다.
2. `sprechen.py`의 `EIG`에 `what`(AI 파트너에게 주는 du 형태의 과제)과 `points`(정할 것 목록)를 쓰고 `python3 sprechen.py ../SODA-Lehrwerk JSON폴더 N`을 실행합니다. 주제 일곱 개, 토론 글, 과제는 시험 JSON에서 옮기고 PDF 17–19쪽과 글자까지 맞는지 확인합니다. 블록 첫머리 주석의 회차 범위와 목차의 말하기 실전 연습 칸 `data-upd`도 고칩니다.
3. 이 저장소에서 `tools/add-sprechen-links.py`의 `MAXN`, `tools/add-paper-submit.py`의 `SP_MAX`, `telc-b2/digital-src/template.html`의 `SPRECHEN_MAX`를 함께 올립니다. 첫째 도구를 실행하면 페이퍼 · 디지털 페이지에 연습 줄이 생깁니다. 제출하기 상자는 이미 있으면 건너뛰므로, 말하기 문장이 없는 상자는 `box(n, label, base)`로 만든 것으로 바꿔 넣습니다. `template.html`을 고친 뒤에는 `python3 digital-src/build-digital.py`를 실행합니다(환경 변수 `SODA_TELC_AUDIO`에 음원 저장소의 경로).
4. SODA-Lehrwerk `notices.json`에 공지를 하나 올립니다.

페이지의 시험 목록과 서버의 목록이 같은지는 브라우저에서 `EXAMS.map(e=>e.id)`를 `EXAM_MAP`과 비교하면 알 수 있습니다.

## 쓰는 법 (1–12회가 같음)

- 합니다체로 씁니다. 자동 응답기처럼 du로 말하는 글의 번역만 해요체입니다.
- 독일어를 그대로 옮길 때만 „…“를 쓰고 한국어 풀이는 ‘…’에 넣습니다. 독일어 낱말 뒤 괄호에 뜻을 씁니다.
- 함정은 왜 고르기 쉬운지와 왜 틀리는지를 함께 씁니다. 사용하지 않는 제목 다섯 개는 모두 어느 한 본문의 함정으로 설명합니다.
- 독일어 낱말 뒤의 조사는 읽는 소리를 따릅니다(mit는, Angebot는, Format가, damit와).
- 듣기 Teil 2는 진행자의 짐작을 바로잡는 문항의 번호를 `tip:`에 적습니다. 듣기 Teil 1은 문항이 없는 뉴스가 몇 번째인지 적습니다.

## 초안 형식 (`N.txt`)

한 줄에 값 하나입니다. 독일어와 한국어의 짝은 처음 나오는 ` = `에서 나눕니다. 인용은 `q: 독일어 => 한국어`, 긴 인용은 `시작 ~~ 끝`으로 줄입니다. `#`으로 시작하는 줄은 건너뜁니다.

```
@L1        tip:   [1 b] o:(글의 주제) q:(1–3) w:(„제목 b“가 들어가야 함) t:(함정: d „제목 그대로“는 …) v: a = b | c = d (3–4짝)
@L2        intro: tip:   [6 b] q: w:(„보기 b“가 들어가야 함) 틀린 보기 두 개(-a: -c:) v:(3–4짝)
@L3        tip:   [11 b] c:(조건) q: w: t:      (x인 문항은 비슷한 안내문을 인용하고 번역을 „(f) “로 시작)
@SB1 제목   tip:   [21 c] s:(채운 문장의 일부, 없으면 문장 전체) k:(번역) w: 틀린 보기 두 개
@SB2       tip:(낱말 15개를 품사별로) unused:(남는 낱말 5개, „NN번의 함정“)
           [31 j machte] s: k: w: x:(헷갈리는 낱말, 있을 때만)      (문장 첫머리에 오면 대문자로)
@H1 @H2 @H3   intro: tip:   [41 F] s:(문항 번역) q: w:
@WA 제목    sit:   p: 한국어 | 독일어 예문 (네 줄)   x: 여섯 줄
@WB 제목    b: Betreff · Anrede · Einleitung · Hauptteil · Schluss · Gruß + Name = …
           m: 모범 답안 문단마다 한 줄(제목 · 인사 · 이름 포함)   r: 표현 = 쓰임 (여덟 줄)
@P1        x: 다섯 줄   r: 일곱 줄
@P2        task: a:(찬성) b:(반대와 중간 해법)
           s: Text vorstellen / Meinung äußern / Erfahrungen einbringen / Lösungen suchen = …   x: 세 줄   r: 여덟 줄
@P3        task: x: 네 줄   r: 여덟 줄
```
