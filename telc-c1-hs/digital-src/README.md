# digital-src

디지털 시험 화면(`digital.html`)과 목록 페이지(`index.html`)의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다. 이 파일을 직접 고칩니다(telc B1 화면에서 출발해 C1 Hochschule용으로 바꾼 최종본) |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 모범 답안, 구술 과제, 목록 페이지용 `index` 블록. 형식은 `SCHEMA.md`. 해설용 `hoertexte`(Hörtexte), `muster`(말하기 모범 예시)는 `erklaerung/pdf-texte.py`가 PDF에서 넣고, `build-digital.py`는 시험 화면에 넣지 않습니다 |
| `in-arbeit/` | 음원을 기다리는 Modelltest의 PDF와 `mtN.json`(지금은 없습니다). 목록에는 「작업 중」으로 보이고 열리지 않습니다. 여는 방법은 `in-arbeit/README.md` |
| `audiolib.py`, `audio.json` | 듣기 음원의 주소와 길이. 1–8회 MP3는 이 앱 폴더에, 9회부터는 `SODA-TELC-AUDIO` 저장소의 `telc-c1-hs/`에 있습니다 |
| `audio-src/` | 9회부터의 듣기 음원을 만드는 원본: 배역, 읽는 글, 검사하고 자르는 스크립트(`audio-src/README.md`) |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다. 음원 주소와 길이는 `audiolib.py`에서 읽습니다 |
| `build-index.py` | `data`, PDF, 음원 길이로 이 앱 폴더의 `index.html`(표지·응시 방식·목록·시험별 페이지)을 만듭니다. `in-arbeit/`에 있는 회차는 「작업 중」 줄로 넣습니다. 다시 만든 뒤에는 저장소 루트에서 `python3 tools/add-sprechen-links.py`, `python3 tools/add-paper-submit.py telc-c1-hs`를 한 번씩 실행합니다 |
| `index-style.css` | `index.html`의 스타일 |
| `validate.py` | `data/mtN.json` 형식 검사. 정답 64개를 PDF 20쪽 Lösungsschlüssel과 대조하고 본문이 PDF에 모두 있는지 찾습니다(해설용 `hoertexte`, `muster`는 대조하지 않습니다). `data/`에 없는 번호는 `in-arbeit/`의 파일을 읽습니다 |
| `guidelib.py`, `build-guide.py`, `build-sprechen.py` | 쓰기·말하기 시험 대비 가이드(`../schreiben-guide.html`, `../sprechen-guide.html`)를 만듭니다. 글은 `guide-data.json`, `sprechen-data.json`에 있고, 모범 답안(350~420단어)과 모범 발표·요약·토론의 단어 수가 범위를 벗어나면 빌드가 멈춥니다 |
| `logo-small.png`, `logo-index.png` | 시험 화면, 목록 페이지의 로고 |
| `fonts/pretendard-soda.woff`, `fonts/pretendard-index.woff` | Pretendard 중 시험 화면, 목록 페이지에 쓰는 글자만 담은 파일(SIL OFL 1.1) |
| `make-font.py` | 시험 화면에 새 한글 문구를 넣어 글자가 빠지면 Pretendard 원본에서 글꼴 파일을 다시 만듭니다. 목록 페이지의 글꼴은 `--index`를 붙여 만듭니다 |
| `erklaerung/` | Modelltest별 해설 페이지(`../telc C1 HS Modelltest N 해설.html`) 원본(`erklaerung/README.md`, 형식은 `erklaerung/FORMAT.md`). 해설 파일이 있으면 `build-index.py`가 시험 페이지의 Lösungsschlüssel 앞에 「해설」 버튼을 넣습니다 |

## 다시 만들기

```
python3 digital-src/validate.py 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20
python3 digital-src/build-digital.py
python3 digital-src/build-index.py
python3 -I digital-src/build-guide.py
python3 -I digital-src/build-sprechen.py
```

`ffprobe`(ffmpeg)와 `pdftotext`·`pdfinfo`(poppler)가 필요합니다. 명령은 이 앱 폴더(`telc-c1-hs/`)에서 실행합니다. 파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치를 자동으로 넣습니다.

## 새 Modelltest 추가

1. 음원 `telc C1 HS Modelltest N.1.mp3` ~ `N.3.mp3`를 `SODA-TELC-AUDIO` 저장소의 `telc-c1-hs/`에 올리고, 이 앱 폴더에는 `telc C1 HS Modelltest N.pdf`만 넣습니다. 음원을 만드는 방법은 `audio-src/README.md`에 있습니다.
2. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다. 정답은 PDF 20쪽의 Lösungsschlüssel과 대조됩니다.
3. 음원 저장소를 이 저장소 옆에 내려받거나 환경 변수 `SODA_TELC_AUDIO`에 그 폴더를 적고 `build-digital.py`, `build-index.py`를 차례로 실행합니다. 길이가 `audio.json`에 적히므로 그다음부터는 음원 저장소가 없어도 다시 만들 수 있습니다.
4. 해설을 만들 때는 `erklaerung/README.md`를 따릅니다(`erkN_lesen.py`, `erkN_hoeren.py` → `build.py … web` → `build-index.py`). `mtN.json`에 `hoertexte`와 `muster`가 없으면 먼저 `pdf-texte.py`를 실행합니다.

시험 화면 주소는 `digital.html#N-lesen`, `digital.html#N-hoeren`, `digital.html#N-schreiben`입니다. 학생의 답과 결과는 학생 브라우저에만 저장됩니다(키 접두어 `sodaTelcC1HS.v1.`).

PDF 쪽 번호(Lösungsschlüssel 20, Musterlösung 21, Hörtexte 25, Kommentar 31)는 `build-digital.py`의 `PAGES`와 `build-index.py`의 `PDF_PAGES`에 있습니다. 쪽 구성이 다른 시험을 추가하면 `build-digital.py`의 `PAGES_OVERRIDE`에 그 시험 번호만 따로 적습니다.

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다.
- 가장 긴 선지가 정답이 되지 않게 합니다. 그렇다고 정답이 늘 가장 짧은 선지가 되지도 않게 합니다(가장 짧은 문항은 셋에 하나쯤). Sprachbausteine처럼 낱말만 고르는 문항은 길이를 보지 않습니다.
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다.
- Hören 음원에서 번호 안내(„Aufgabe sechsundfünfzig“ …, „Sprecher eins“ …)가 제 글 바로 앞에 있는지, 문항마다 끝까지 나오는지 확인합니다. telc B1 4 · 5회 Teil 3에서 57 · 58번은 말이 중간에 끊기고 59 · 60번은 빠진 적이 있습니다.

## 시험 구성(telc Deutsch C1 Hochschule)

| 모듈 | 시간 | 구성 | 점수 |
|---|---|---|---|
| Lesen + Sprachbausteine | 90분 | Lesen 1 문장 넣기 1–6, Lesen 2 단락 찾기 7–12, Lesen 3 richtig/falsch/nicht im Text 13–23과 제목 고르기 24, Sprachbausteine 25–46(a–d) | Lesen 1·2·3 문항당 2점, Sprachbausteine 문항당 1점(최대 70점) |
| Hören | 40분(음원은 모두 한 번만, 약 35분) | Teil 1 여덟 명의 의견 47–54, Teil 2 라디오 방송 55–64(a/b/c), Teil 3 강연 메모 65–74(직접 쓰기) | Teil 1 문항당 1점, Teil 2·3 문항당 2점(최대 48점) |
| Schreiben | 70분 | 두 주제 중 하나를 골라 350단어 이상 | 48점(선생님 채점) |
| Sprechen | 약 16분 | 디지털 화면에는 넣지 않음. PDF 16–19쪽 | 48점 |

필기(Lesen·Hören·Schreiben) 만점은 166점이고 합격선은 60 %(99점)입니다. 디지털 화면은 Lesen과 Hören을 자동 채점하고, Hören Teil 3(메모)은 제출 뒤 학생이 정답 예시와 비교해 ✓/✗로 스스로 채점합니다(표시하지 않으면 0점). Schreiben은 정답 예시와 구성 힌트를 보여 줍니다.

## 데이터를 만든 방법

- 다섯 시험의 PDF 모두 글자층이 있어 `pdftotext`로 읽었습니다. `validate.py`가 정답 64개와 본문 전체를 PDF와 자동으로 대조합니다.
- Hören 시간은 시험지에 적힌 40분입니다. 음원이 더 길면 `build-digital.py`가 음원 길이 + 2분으로 늘립니다.
- 시험 화면의 한글 문구는 글꼴 파일에 들어 있는 글자만 씁니다. 새 문구를 넣을 때는 `make-font.py`로 글꼴을 다시 만들어야 하며, 원본 글꼴이 없으면 빠진 글자는 시스템 글꼴로 나옵니다(현재 ‘₂’ 한 글자).
