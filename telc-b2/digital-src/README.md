# telc Deutsch B2 디지털 시험 (digital.html)

- `data/mt1–12.json`: 문제 데이터 (PDF에서 옮긴 것, 정답은 Lösungsschlüssel S. 20과 대조). 형식은 `SCHEMA.md`.
- `in-arbeit/`: 음원을 기다리는 Modelltest(지금은 없음)의 PDF, `mtN.json`, 듣기 대본. 목록에는 「작업 중」으로 보이고 열리지 않습니다. 여는 방법은 `in-arbeit/README.md`.
- `template.html`: 시험 화면 (HTML/CSS/JS 한 파일). `build-digital.py`가 데이터·로고·글꼴을 넣어 이 앱 폴더에 `digital.html`을 만듭니다.
- `open-test.py`: 음원이 준비된 회차를 엽니다(파일 옮기기, 목록 두 줄, `#mN` · `#dN` 페이지, 번호 범위).
- `audiolib.py`, `audio.json`: 듣기 음원의 주소와 길이. 1–7회 MP3는 이 앱 폴더에, 8회부터는 `SODA-TELC-AUDIO` 저장소의 `telc-b2/`에 있습니다.
- `audio-src/`: 8회부터의 듣기 음원을 만드는 원본(대본, 배역, 소리, 자르고 섞는 스크립트). `audio-src/README.md`에 재생 순서와 만드는 방법이 있습니다.
- 검사: `python3 digital-src/validate.py 1 2 3 4 5 6 7 8 9 10 11 12`
- 빌드: `python3 digital-src/build-digital.py`. 음원 저장소를 이 저장소 옆에 내려받거나 환경 변수 `SODA_TELC_AUDIO`에 그 폴더를 적으면 길이를 다시 재서 `audio.json`에 적습니다. 그다음부터는 음원 저장소가 없어도 다시 만들 수 있습니다.
- `guidelib.py`, `build-guide.py`, `build-sprechen.py`: 쓰기·말하기 시험 대비 가이드(`schreiben-guide.html`, `sprechen-guide.html`)를 만듭니다. 글은 `guide-data.json`, `sprechen-data.json`에 있고, 모범 답안(본문 150~185단어)과 모범 대화의 단어 수가 범위를 벗어나면 빌드가 멈춥니다.
- 가이드 빌드: `python3 -I digital-src/build-guide.py`, `python3 -I digital-src/build-sprechen.py`
- 응시 방식 화면의 가이드 카드 두 장은 `index.html`에 직접 넣었습니다(이 폴더에는 `index.html`을 만드는 스크립트가 없습니다).
- 글꼴(Pretendard, OFL)은 `make-font.py`로 부분 추출합니다.
- 명령은 이 앱 폴더(`telc-b2/`)에서 실행합니다. 파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치를 자동으로 넣습니다.

공식 DIGItelc 화면의 복제가 아니라, 공개된 정보(좌우 분할, 컴퓨터 입력, 형광펜, 단어 수 표시 등)에 맞춘 연습용 화면입니다.

## 새 회차의 문항과 음원

지문을 읽거나 듣지 않고는 답을 줄일 수 없게 합니다. 새 Modelltest를 만들 때 지키고, 이미 있는 회차는 그 문항을 다른 이유로 고칠 때 함께 맞춥니다(PDF의 문제 · Lösungsschlüssel · Kommentar, `mtN.json`, 해설).

- 정답 글자(a/b/c)는 무작위로 정합니다. 이웃한 두 문항의 정답 글자가 같아도 바꾸지 않습니다(세 쌍에 한 쌍쯤 같은 글자가 나옵니다). 글자를 고르게 돌리면 앞 문항의 답으로 다음 문항의 선지 하나를 지울 수 있습니다.
- 같은 Teil의 정답 배열이 다른 회차와 같으면 다시 정합니다. Sprachbausteine Teil 1도 같습니다.
- 가장 긴 선지가 정답이 되지 않게 합니다. 그렇다고 정답이 늘 가장 짧은 선지가 되지도 않게 합니다(가장 짧은 문항은 셋에 하나쯤). Sprachbausteine처럼 낱말만 고르는 문항은 길이를 보지 않습니다.
- 틀린 선지는 지문에 나온 내용을 다르게 엮어 만듭니다. 상식으로 버릴 수 있는 말이나 nie, nur, alle 같은 극단적인 말만으로 틀리게 만들지 않습니다.
- Hören 문항은 대본에 근거가 나오는 순서로 번호를 붙입니다.
- Hören 음원에서 번호 안내(„Aufgabe sechsundfünfzig“ …, „Sprecher eins“ …)가 제 글 바로 앞에 있는지, 문항마다 끝까지 나오는지 확인합니다. telc B1 4 · 5회 Teil 3에서 57 · 58번은 말이 중간에 끊기고 59 · 60번은 빠진 적이 있습니다.

## 2026.12.27에 고친 것

8 · 9 · 10회의 문장 난도를 공식 문제에 맞췄습니다. 8회는 Lesen Teil 1 · 2, Sprachbausteine 두 편, Hören Teil 1 · 2, 9회는 Lesen Teil 1, Sprachbausteine 두 편, Hören Teil 1 · 2, 10회는 Hören Teil 1 · 2의 문장을 고쳤습니다. 문항과 정답은 그대로입니다. PDF는 `SODA-Modelltest-QUELLEN`의 `telc-b2/werkzeuge/`로 전체를 다시 만들었고, 음원은 `audio-src/README.md`를 보십시오.

## 해설

1–12회 시험 페이지에는 Lösungsschlüssel 앞에 「해설」 버튼이 있고, `telc B2 Modelltest N 해설.html`로 연결됩니다. 원본과 다시 만드는 방법은 `erklaerung/README.md`에 있습니다.

## 작문 연습

Modelltest 1–5의 시험 페이지(페이퍼는 Schriftlicher Ausdruck 영역, 디지털은 Schreiben 줄 아래)에 「작문 연습」 줄이 있고, `telc B2 Modelltest N 작문 연습.html`로 연결됩니다. Aufgabe A·B마다 B1 답안을 주어진 B2 표현으로 고쳐 쓰는 연습지입니다. 원본과 다시 만드는 방법은 `schreibuebung/README.md`에 있습니다.
