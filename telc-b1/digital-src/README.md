# digital-src

디지털 시험 화면(`digital.html`)과 목록 페이지(`index.html`)의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다. 직접 고치지 않고 `make_template.py`로 만듭니다 |
| `b2.template.html` | telc B2 시험 화면 원본(변경 없는 복사본). `make_template.py`의 입력입니다 |
| `make_template.py` | `b2.template.html`에서 B1용 `template.html`을 만듭니다(Lesen·Hören·Schreiben 구성, 점수, 이메일 한 통, 단어 수 제한 없음) |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 모범 답안, 목록 페이지용 `index` 블록. 형식은 `SCHEMA.md` |
| `in-arbeit/` | 음원을 기다리는 Modelltest의 PDF와 `mtN.json`(지금은 없습니다). 목록에는 「작업 중」으로 보이고 열리지 않습니다. 여는 방법은 `in-arbeit/README.md` |
| `audiolib.py`, `audio.json` | 듣기 음원의 주소와 길이. 1–8회 MP3는 이 앱 폴더에, 9회부터는 `SODA-TELC-AUDIO` 저장소의 `telc-b1/`에 있습니다 |
| `audio-src/` | 9회부터의 듣기 음원을 만드는 원본: 배역, 읽는 글, 소리, 자르고 섞는 스크립트(`audio-src/README.md`) |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다. 음원 길이는 `audiolib.py`에서 읽어 Hören 시간(올림한 분 + 2분)을 정합니다 |
| `build-index.py` | `data`, PDF, 음원 길이로 이 앱 폴더의 `index.html`(표지·응시 방식·목록·시험별 페이지)을 만듭니다. `in-arbeit/`에 있는 회차는 「작업 중」 줄로 넣습니다 |
| `guidelib.py`, `build-guide.py`, `build-sprechen.py` | 쓰기·말하기 시험 대비 가이드(`schreiben-guide.html`, `sprechen-guide.html`)를 만듭니다. 글은 `guide-data.json`, `sprechen-data.json`에 있고, 모범 답안·대화의 단어 수가 범위를 벗어나면 빌드가 멈춥니다 |
| `index-style.css` | `index.html`의 스타일 |
| `erklaerung/` | Modelltest별 해설 페이지 원본(`erklaerung/README.md`). 해설 파일이 있으면 `build-index.py`가 시험 페이지에 「해설」 버튼을 넣습니다 |
| `validate.py` | `data/mtN.json` 형식 검사. PDF에 글자층이 있으면 정답 40개를 Lösungsschlüssel와 대조하고 본문 누락을 찾습니다 |
| `logo-small.png`, `logo-index.png` | 시험 화면, 목록 페이지의 로고 |
| `fonts/pretendard-soda.woff`, `fonts/pretendard-index.woff` | Pretendard 중 시험 화면, 목록 페이지에 쓰는 글자만 담은 파일(SIL OFL 1.1) |
| `make-font.py` | 시험 화면에 새 한글 문구를 넣어 글자가 빠지면 Pretendard 원본에서 글꼴 파일을 다시 만듭니다. 목록 페이지의 글꼴은 `--index`를 붙여 만듭니다 |

## 다시 만들기

```
python3 digital-src/make_template.py       # template.html을 고쳤을 때만 (b2.template.html에서 다시 만듭니다)
python3 digital-src/validate.py 1 2 3 4 5
python3 digital-src/build-digital.py
python3 digital-src/build-index.py
python3 -I digital-src/build-guide.py      # 쓰기 가이드
python3 -I digital-src/build-sprechen.py   # 말하기 가이드
```

`ffprobe`(ffmpeg)와 `pdftotext`(poppler)가 필요합니다. 명령은 이 앱 폴더(`telc-b1/`)에서 실행합니다. `build-index.py` 다음에는 저장소 루트에서 `python3 tools/add-sprechen-links.py`와 `python3 tools/add-paper-submit.py telc-b1`을 실행합니다. 파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치를 자동으로 넣습니다.

## 새 Modelltest 추가

1. 음원 `telc B1 Modelltest N.1.mp3` ~ `N.3.mp3`를 `SODA-TELC-AUDIO` 저장소의 `telc-b1/`에 올리고, 이 앱 폴더에는 `telc B1 Modelltest N.pdf`만 넣습니다. 음원을 만드는 방법은 `audio-src/README.md`에 있습니다.
2. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다. 정답은 PDF 19쪽의 Lösungsschlüssel과 대조합니다.
3. 음원 저장소를 이 저장소 옆에 내려받거나 환경 변수 `SODA_TELC_AUDIO`에 그 폴더를 적고 `build-digital.py`, `build-index.py`를 차례로 실행합니다. 길이가 `audio.json`에 적히므로 그다음부터는 음원 저장소가 없어도 다시 만들 수 있습니다.

시험 화면 주소는 `digital.html#N-lesen`, `digital.html#N-hoeren`, `digital.html#N-schreiben`입니다. 학생의 답과 결과는 학생 브라우저에만 저장됩니다(키 접두어 `sodaTelcB1.v1.`). 문항을 고쳐 정답 글자가 달라지면, 그 전에 푼 기록의 결과 화면에 안내 문장이 나옵니다(점수와 ✓/✗는 푼 날 저장한 것 그대로).

PDF 쪽 번호(Lösungsschlüssel 19, Musterlösung 20, Hörtexte 22, Kommentar 24)는 `build-digital.py`의 `PAGES`와 `build-index.py`의 `PDF_PAGES`에 있습니다. 쪽 구성이 다른 시험을 추가하면 `build-digital.py`의 `PAGES_OVERRIDE`에 그 시험 번호만 따로 적습니다.

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다. Sprachbausteine Teil 1도 같습니다.
- 가장 긴 선지가 정답이 되지 않게 합니다. 그렇다고 정답이 늘 가장 짧은 선지가 되지도 않게 합니다(가장 짧은 문항은 셋에 하나쯤). Sprachbausteine처럼 낱말만 고르는 문항은 길이를 보지 않습니다.
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다.
- Hören 음원에서 번호 안내(„Aufgabe sechsundfünfzig“ …, „Sprecher eins“ …)가 제 글 바로 앞에 있는지, 문항마다 끝까지 나오는지 확인합니다. telc B1 4 · 5회 Teil 3에서 57 · 58번은 말이 중간에 끊기고 59 · 60번은 빠진 적이 있습니다.

## 시험 구성(telc Deutsch B1)

| 모듈 | 시간 | 구성 | 점수 |
|---|---|---|---|
| Lesen + Sprachbausteine | 90분 | Teil 1 제목 연결 1–5, Teil 2 기사 선택 6–10, Teil 3 광고 연결 11–20(해당 없음 x), Sprachbausteine 1 선택 21–30, Sprachbausteine 2 단어 상자 31–40 | Teil 1·2 문항당 5점, Teil 3 문항당 2,5점, Sprachbausteine 문항당 1,5점(최대 105점) |
| Hören | 약 20–30분(음원 길이로 계산) | Teil 1 짧은 글 5개 41–45(1회), Teil 2 대화 46–55(2회), Teil 3 짧은 글 5개 56–60(2회), 모두 richtig/falsch | Teil 1·3 문항당 5점, Teil 2 문항당 2,5점(최대 75점) |
| Schreiben | 30분 | 이메일 한 통 답장, Leitpunkt 4개. 최소 단어 수는 시험지에 없음 | 45점(선생님 채점) |
| Sprechen | 약 15분 | 디지털 화면에는 넣지 않음. PDF 15–18쪽 | 75점 |

필기(Lesen·Hören·Schreiben) 합격선은 60 %(225점 중 135점)입니다. 디지털 화면은 Lesen과 Hören을 자동 채점하고 Schreiben은 모범 답안과 Leitpunkt 해설을 보여 줍니다.

## 2026.12.27에 고친 것

- **1–5회 분량:** Lesen, Sprachbausteine, Hören의 글을 telc Übungstest 1의 낱말 수에 맞춰 줄였습니다(Teil마다 ±10 % 안). 문항과 정답 글자는 그대로입니다.
- **1–5회 Sprachbausteine 순서:** 공식 문제와 6–10회처럼 Teil 1을 친구에게 쓰는 편지, Teil 2를 격식을 갖춘 편지로 바꿨습니다. 문제 유형과 번호(21–30 a/b/c, 31–40 단어 상자)는 그대로이고, 두 편지의 자리가 바뀌면서 21–40번 문항은 새로 냈습니다. 그 전에 푼 기록의 결과 화면에는 정답이 달라졌다는 안내가 나옵니다.
- **풀다가 만 시험:** 자리를 바꾸기 전 판(`build`가 202612271942보다 앞)에서 시작해 아직 내지 않은 1–5회 시험을 「Prüfung fortsetzen」으로 이어 풀면, 다른 문항의 답이 된 21–40번을 지우고 알림 창을 띄웁니다. 듣기는 음원이 짧아졌으므로 멈춘 Teil의 처음부터 들려줍니다(`template.html`의 `SB_TAUSCH`). 이미 낸 결과의 점수는 그대로이고, 결과 화면에 문항을 고쳤다는 안내가 나옵니다.
- **7–9회 문장:** Lesen, Sprachbausteine, Hören에서 관계문과 부문장이 많던 문장을 나누거나 줄였습니다. 문항과 정답은 그대로입니다.
- PDF는 1–5회는 `SODA-Modelltest-QUELLEN`의 `telc-b1/1-5/seiten.py`로 열 쪽만, 7–9회는 같은 저장소의 원고로 전체를 다시 만들었습니다. 음원은 `audio-src/README.md`를 보십시오.

## 데이터를 만든 방법

- Modelltest 1–4의 처음 PDF에는 글자층이 없었습니다(글자가 윤곽선 도형). 글자 모양을 맞춰 읽고 사전으로 고친 뒤 tesseract OCR과 대조해 오류를 잡았고, 광고 상자는 사람이 직접 옮겨 적었습니다. 정답은 Lösungsschlüssel 쪽(19쪽)의 이미지와 눈으로 대조했습니다. 2026.12.27에 새로 조판한 열 쪽(3, 4, 7–10, 19, 22–24)에는 글자층이 있어서 `validate.py`가 정답과 이 쪽들의 글을 자동으로 대조하고, 나머지 쪽은 건너뜁니다.
- Modelltest 5의 PDF에는 글자층이 있어 `validate.py`가 정답과 본문을 PDF와 자동으로 대조합니다.
- Hören 시간은 시험지에 적혀 있지 않아 음원 길이에서 계산합니다.
