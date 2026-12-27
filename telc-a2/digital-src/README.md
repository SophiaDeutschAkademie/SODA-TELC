# digital-src

디지털 시험 화면(`digital.html`), 목록 페이지(`index.html`), 가이드, 해설의 원본입니다. 학생은 이 폴더를 쓰지 않습니다.

| 파일 | 내용 |
|---|---|
| `template.html` | 시험 화면 코드. 모든 Modelltest가 함께 씁니다. telc B1의 화면에서 A2용으로 만들었습니다(메모 채우기, 층별 안내판, 신청서, 이메일 한 통) |
| `data/mtN.json` | Modelltest N의 지문, 문항, 정답, 쓰기 과제, 듣기 대본(`skript`), 목록 페이지용 `index` 블록. 형식은 `SCHEMA.md` |
| `audio.json`, `audiolib.py` | 듣기 음원의 주소와 길이. 음원은 이 저장소가 아니라 `SODA-TELC-AUDIO`의 `telc-a2/`에 있습니다 |
| `audio-src/` | 듣기 음원을 만드는 원본: 배역, 읽는 글, 자르고 붙이는 스크립트(`audio-src/README.md`) |
| `build-digital.py` | `data`와 `template.html`을 합쳐 이 앱 폴더의 `digital.html`을 만듭니다 |
| `build-index.py` | `data`, PDF, 음원 길이로 이 앱 폴더의 `index.html`(표지·응시 방식·목록·시험별 페이지)을 만듭니다. `in-arbeit/`에 있는 회차는 「작업 중」 줄로 넣습니다 |
| `guidelib.py`, `build-guide.py`, `build-sprechen.py` | 쓰기·말하기 시험 대비 가이드(`schreiben-guide.html`, `sprechen-guide.html`)를 만듭니다. 글은 `guide-data.json`, `sprechen-data.json`에 있습니다. 모범 답안의 단어 수, 고른 항목 수, 대화의 순서가 맞지 않으면 빌드가 멈춥니다 |
| `index-style.css` | `index.html`의 스타일(telc B1과 같음) |
| `erklaerung/` | Modelltest별 해설 페이지 원본(`erklaerung/README.md`). 해설 파일이 있으면 두 빌드가 「해설」 버튼을 넣습니다 |
| `validate.py` | `data/mtN.json`의 형식을 검사하고 정답을 PDF 18쪽 Lösungsschlüssel과, 글을 PDF와 대조합니다 |
| `logo-small.png`, `logo-index.png` | 시험 화면, 목록 페이지의 로고 |
| `fonts/…woff`, `make-font.py` | Pretendard 중 화면에 쓰는 글자만 담은 파일(SIL OFL 1.1). 새 한글 문구를 넣어 글자가 빠지면 `python3 digital-src/make-font.py PretendardVariable.ttf`, 목록 페이지는 `--index`를 붙여 다시 만듭니다 |

## 다시 만들기

이 앱 폴더(`telc-a2/`)에서 실행합니다. `ffprobe`(ffmpeg)와 `pdftotext`(poppler)가 필요합니다.

```
python3 digital-src/validate.py
for n in 1 2 3 4 5; do python3 -I digital-src/erklaerung/build.py . $n PretendardVariable.ttf "telc A2 Modelltest $n 해설.html" web; done
python3 digital-src/build-digital.py
python3 digital-src/build-index.py
(cd .. && python3 tools/add-paper-submit.py telc-a2)
python3 -I digital-src/build-guide.py
python3 -I digital-src/build-sprechen.py
```

파일을 다시 만들 때마다 `../tools/soda-theme.py`가 Lehrwerk 공통 다크 모드 스위치와 학습 저장(`soda-sync`) 줄을 넣습니다.

## 음원

- 주소: `https://sophiadeutschakademie.github.io/SODA-TELC-AUDIO/telc-a2/telc A2 Modelltest N.k.mp3`(k = Teil 1–3). 시험 페이지와 같은 도메인이라 재생, 다운로드 버튼, 답안 저장에 영향이 없습니다.
- 길이는 `audio.json`에 적혀 있습니다. 음원을 바꾸면 음원 저장소를 이 저장소 옆에 두거나 환경 변수 `SODA_TELC_AUDIO`에 그 경로를 넣고 `build-digital.py`를 실행합니다. 그러면 길이를 다시 재서 `audio.json`을 고칩니다.
- Teil 1은 두 번, Teil 2는 한 번, Teil 3은 두 번 들려줍니다. 문제를 읽는 시간과 답을 쓰는 시간이 음원에 들어 있어 학생은 한 번만 재생하면 됩니다.
- Teil 1 메시지와 전화로 하는 대화(5회 Teil 3에서 Elin의 목소리)는 전화 음질, Teil 2는 라디오 음질입니다. 장면에 맞는 배경음, 신호음, 라디오 음악을 작게 넣었습니다. 회차별 소리는 `audio-src/README.md`에 있습니다.

## 새 Modelltest 추가

1. 이 앱 폴더에 `telc A2 Modelltest N.pdf`(24쪽)와 `img/mtN-….webp`를, 음원 저장소의 `telc-a2/`에 `telc A2 Modelltest N.1.mp3`–`N.3.mp3`를 올립니다.
2. `SCHEMA.md` 형식으로 `data/mtN.json`을 만들고 `validate.py`로 확인합니다.
3. 해설 데이터를 쓰고(`erklaerung/FORMAT.md`) 위의 명령을 차례로 실행합니다.

음원이 아직 없으면 PDF와 `mtN.json`을 `in-arbeit/`에 둡니다. 목록에는 「작업 중」으로 보이고 열리지 않습니다.

시험 화면 주소는 `digital.html#N-hoeren`(듣기)과 `digital.html#N-lesen`(읽기와 쓰기)입니다. 학생의 답과 결과는 학생 브라우저에 저장되고(키 접두어 `sodaTelcA2.v1.`), 학습 포탈에 로그인하면 서버에도 저장됩니다.

PDF 쪽 번호(Lösungsschlüssel 18, Musterlösungen 19, 말하기 예시 20, Hörtexte 21, Kommentar 23)는 `build-digital.py`의 `PAGES`와 `build-index.py`의 `PDF_PAGES`에 있습니다.

## 시험 구성(telc Deutsch A2 · Start Deutsch 2)

| 모듈 | 시간 | 구성 | 점수 |
|---|---|---|---|
| Hören | 약 20분 | Teil 1 전화 메시지 5개, 메모 채우기 1–5(2회) · Teil 2 라디오 5개, a/b/c 6–10(1회) · Teil 3 대화, 사람과 a–i 연결 11–15(2회) | 15점 |
| Lesen und Schreiben | 50분(합쳐서) | Lesen Teil 1 안내판 1–5(a/b/c) · Teil 2 신문 글 6–10(+/–) · Teil 3 광고 a–h 연결 11–15(해당 없음 x) · Schreiben Teil 1 신청서 빈칸 5개 · Teil 2 이메일(항목 네 개 가운데 세 개, 약 40단어) | Lesen 15점, Schreiben 5 + 10점 |
| Sprechen | 약 15분 | 자기소개 · 묻고 답하기 · 함께 계획하기. 디지털 화면에는 넣지 않음(PDF 13–16쪽) | 3 + 6 + 6점 |

모두 60점이고 36점(60%)부터 합격입니다. 디지털 화면은 실제 시험처럼 읽기와 쓰기를 한 모듈(50분)로 묶습니다. 듣기, 읽기, 신청서 빈칸은 자동으로 채점하고 이메일은 모범 답안과 비교하게 합니다. 듣기 Teil 1과 신청서는 철자가 조금 틀려도 무슨 단어인지 알 수 있으면 맞는 것으로 봅니다(숫자, 날짜, 이름은 정확해야 합니다). 자동 판정이 틀렸을 때는 결과 화면의 ✓/✗ 버튼으로 고칩니다.

「말하기 실전 연습」(SODA-Lehrwerk `sprechen/`)은 1~5회가 있습니다(2026.12.27). 새 회차를 거기에 넣은 뒤에는 저장소 루트의 `tools/add-sprechen-links.py`(`MAXN`), `tools/add-paper-submit.py`(`SP_MAX`), `template.html`·`digital.html`의 `SPRECHEN_MAX`를 함께 올립니다.
