# in-arbeit

음원을 기다리는 Modelltest를 두는 폴더입니다. 지금은 비어 있습니다(9·10회는 2026.12.24에 여기 올렸다가 12.25에 음원을 넣고 열었습니다). 여기에 둔 회차는 목록 페이지의 두 목록에 「작업 중」으로 보이고, 눌러도 열리지 않습니다.

| 파일 | 내용 |
|---|---|
| `telc B1 Modelltest N.pdf` | 문제지 24쪽(정답 19쪽, 모범 답안 20쪽, 듣기 대본 22–23쪽, 해설 24쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과 |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 앞 회차 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`와 `build-index.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

파일을 고친 뒤에는 앱 폴더(`telc-b1/`)에서 `python3 digital-src/validate.py digital-src/in-arbeit/mt11.json`처럼 경로를 적어 검사합니다. PDF는 `mtN.json` 옆에 있는 것을 씁니다.

## 여는 방법 (음원이 준비된 N회)

1. 음원 `telc B1 Modelltest N.1.mp3` ~ `N.3.mp3`를 `SODA-TELC-AUDIO` 저장소의 `telc-b1/`에 올립니다. 대본은 PDF 22–23쪽에 있고, 음원을 만드는 방법은 `../audio-src/README.md`에 있습니다.
2. PDF 23쪽의 「Hinweise zur Aufnahme」를 완성된 음원에 맞게 고칩니다(목소리, 소리, 길이).
3. `git mv`로 PDF는 앱 폴더에, `mtN.json`은 `../data/`에 옮깁니다.
4. 음원 저장소의 위치를 환경 변수 `SODA_TELC_AUDIO`에 적고(이 저장소 옆에 있으면 필요 없음) 앱 폴더에서 `validate.py N`, `build-digital.py`를 실행합니다. 길이가 `../audio.json`에 적힙니다. 글꼴에 없는 독일어 글자가 있다는 안내가 나오면 `make-font.py`를 먼저 실행합니다.
5. `build-index.py`를 실행하면 그 회차는 화살표가 있는 줄이 되고 `#N`, `#dN` 페이지가 생깁니다. 남은 회차는 계속 「작업 중」으로 나옵니다.
6. 저장소 루트에서 `python3 tools/add-sprechen-links.py`와 `python3 tools/add-paper-submit.py telc-b1`을 실행합니다. 말하기 실전 연습(SODA-Lehrwerk `sprechen/`)에는 지금 10회까지 있어서 11회부터는 그 줄이 나오지 않습니다. 새 회차를 거기에 넣은 뒤에는 `add-sprechen-links.py`의 `MAXN`, `add-paper-submit.py`의 `SP_MAX`, `../template.html`의 `SPRECHEN_MAX`를 함께 올립니다.
7. `git diff`로 앞 회차 화면이 달라지지 않았는지 확인합니다.
8. 저장소 README, 시작 페이지(`index.html`), SODA-Lehrwerk 목차의 개수를 고칩니다.

해설 페이지는 6회부터 아직 없습니다. 해설을 만들면 `build-index.py`가 「해설」 버튼을 넣습니다(`../erklaerung/README.md`).
