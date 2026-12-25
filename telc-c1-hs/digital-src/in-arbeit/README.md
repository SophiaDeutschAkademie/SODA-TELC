# in-arbeit

음원을 기다리는 Modelltest를 두는 폴더입니다. 지금은 비어 있습니다(9–20회는 2026.12.24에 여기 올렸다가 12.25에 음원을 넣고 열었습니다). 여기에 둔 회차는 목록 페이지의 두 목록에 「작업 중」으로 보이고, 눌러도 열리지 않습니다.

| 파일 | 내용 |
|---|---|
| `telc C1 HS Modelltest N.pdf` | 문제지 34쪽(정답 20쪽, 모범 답안 21–24쪽, 듣기 대본 25–30쪽, 해설 31–34쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과. 해설 페이지에 쓰는 `hoertexte`(듣기 대본)와 `muster`(말하기 모범 예시)도 들어 있습니다 |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 앞 회차 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`와 `build-index.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

파일을 고친 뒤에는 앱 폴더(`telc-c1-hs/`)에서 `python3 digital-src/validate.py 21`처럼 번호를 적어 검사합니다. `data/`에 없는 번호는 이 폴더의 파일을 읽습니다. 「Text nicht im PDF gefunden」이 나온 회차는 PDF를 눈으로 확인합니다. 9–14, 17, 20회에서 한 줄씩 나오는 것은 모범 답안 한 단락이 21쪽과 22쪽에 걸쳐 있어서이며, 글은 같습니다.

## 여는 방법 (음원이 준비된 N회)

1. 음원 `telc C1 HS Modelltest N.1.mp3` ~ `N.3.mp3`를 `SODA-TELC-AUDIO` 저장소의 `telc-c1-hs/`에 올립니다. 대본은 PDF 25–30쪽에 있고, 음원을 만드는 방법은 `../audio-src/README.md`에 있습니다. 한 회의 음원은 약 34 MB입니다. 올리기 전에 음원 저장소 전체가 1 GB 안인지 확인합니다.
2. `git mv`로 PDF는 앱 폴더에, `mtN.json`은 `../data/`에 옮깁니다.
3. 음원 저장소의 위치를 환경 변수 `SODA_TELC_AUDIO`에 적고(이 저장소 옆에 있으면 필요 없음) 앱 폴더에서 `validate.py N`, `build-digital.py`를 실행합니다. 길이가 `../audio.json`에 적힙니다. 글꼴에 없는 글자가 있다는 안내가 나오면 `make-font.py`를 먼저 실행합니다.
4. `build-index.py`를 실행하면 그 회차는 화살표가 있는 줄이 되고 `#N`, `#dN` 페이지가 생깁니다. 남은 회차는 계속 「작업 중」으로 나옵니다.
5. 저장소 루트에서 `python3 tools/add-sprechen-links.py`와 `python3 tools/add-paper-submit.py telc-c1-hs`, `python3 tools/seo.py`를 실행합니다. 새 회차의 말하기 실전 연습은 순서대로 넣습니다. 먼저 말하기 서버(`soda-sprechen-worker`의 `worker.js`)의 `EXAM_MAP`에 시험 id(`telc-c1-hs-N`)를 더해 배포하고, 다음으로 SODA-Lehrwerk `sprechen/index.html`에 과제를 넣고, 마지막으로 `add-sprechen-links.py`의 `MAXN`을 올립니다. 서버가 모르는 id로 연습을 시작하면 ‘알 수 없는 시험입니다’라는 안내가 나옵니다.
6. `git diff`로 앞 회차 화면이 달라지지 않았는지 확인합니다.
7. 저장소 README, 시작 페이지(`index.html`), SODA-Lehrwerk 목차의 개수를 고칩니다.

해설 페이지는 1–20회 모두 있습니다. 새 회차의 해설을 만들면 `build-index.py`가 「해설」 버튼을 넣습니다(`../erklaerung/README.md`). 9–20회의 `hoertexte`와 `muster`는 원고에서 바로 넣었으므로 `pdf-texte.py`는 실행하지 않습니다. PDF에서 다시 읽으면 강연의 단락 나눔이 달라집니다.
