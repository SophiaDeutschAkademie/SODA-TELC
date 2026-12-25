# in-arbeit

음원을 기다리는 Modelltest를 두는 폴더입니다. 지금은 비어 있습니다. 8–12회는 2026.12.25에 음원을 넣고 열었습니다. 여기에 있는 회차는 목록 페이지의 두 목록에 「작업 중」으로 보이고, 눌러도 열리지 않습니다.

| 파일 | 내용 |
|---|---|
| `telc B2 Modelltest N.pdf` | 문제지 27쪽(문제 19쪽, 정답 · 모범 답안 · 듣기 대본 · 해설 8쪽) |
| `mtN.json` | 디지털 시험 데이터. 형식은 `../SCHEMA.md`, `../validate.py` 통과 |
| `hoertexte-N.json` | 듣기 대본(Teil 1–3, 화자 이름)과 녹음 안내(목소리, 배경 소리, 발음) |

앱 폴더와 `data/`에 두지 않는 이유는 두 가지입니다. 앞 회차 주소에서 번호만 바꿔 문제지를 여는 일을 막고, `build-digital.py`가 음원이 없는 회차에서 멈추지 않게 합니다.

## 여는 방법 (음원이 준비된 N회)

1. 음원 `telc B2 Modelltest N.1.mp3` ~ `N.3.mp3`(Hörverstehen Teil 1–3)를 `SODA-TELC-AUDIO` 저장소의 `telc-b2/`에 올립니다. 대본과 녹음 안내는 `hoertexte-N.json`에, 음원을 만드는 방법은 `../audio-src/README.md`에 있습니다.
2. 음원 저장소의 위치를 환경 변수 `SODA_TELC_AUDIO`에 적고(이 저장소 옆에 있으면 필요 없음) 앱 폴더(`telc-b2/`)에서 `python3 digital-src/open-test.py N`을 실행합니다. 여러 회차는 번호를 이어 적습니다.
   - PDF는 앱 폴더로, `mtN.json`은 `../data/`로, `hoertexte-N.json`은 `../audio-src/`로 옮깁니다.
   - `index.html`에서 두 목록의 「작업 중」 줄을 링크로 바꾸고, `#mN` · `#dN` 페이지를 7회와 같은 형식으로 넣고, 번호 범위와 표지의 「Modelltest 1–…」를 고칩니다.
   - 페이지에 나오는 제목은 `open-test.py`의 `SEITEN`에 있습니다(12회까지 적어 둠).
3. `validate.py N`, `build-digital.py`를 실행합니다. 글꼴에 없는 글자가 있다는 안내가 나오면 `make-font.py`를 먼저 실행합니다.
4. `hoertexte-N.json`의 녹음 안내(`umsetzung`)를 완성된 음원에 맞게 고칩니다.
5. 「해설」 버튼은 해설 페이지를 만든 뒤에 넣습니다. 말하기 실전 연습(SODA-Lehrwerk `sprechen/`)에는 12회까지 있어서 13회부터는 그 줄이 없습니다. 새 회차를 거기에 넣은 뒤에는(서버 저장소 soda-sprechen-worker의 `EXAM_MAP`이 먼저입니다) `../template.html`의 `SPRECHEN_MAX`, 저장소 `tools/add-sprechen-links.py`의 `MAXN`, `tools/add-paper-submit.py`의 `SP_MAX`를 함께 올립니다.
6. `git diff`로 앞 회차 화면이 달라지지 않았는지 확인합니다.
7. 저장소 README, 시작 페이지(`index.html`), SODA-Lehrwerk 목차의 개수를 고치고 저장소 루트에서 `python3 tools/seo.py`를 실행합니다.
