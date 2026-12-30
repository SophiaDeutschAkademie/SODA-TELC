# erklaerung (telc Deutsch C1 Hochschule)

Modelltest별 해설 페이지(`telc C1 HS Modelltest N 해설.html`)의 원본입니다. Modelltest 1–20이 있습니다.

| 파일 | 내용 |
|---|---|
| `erkN_lesen.py` | Modelltest N의 Lesen 1–24(Teil 1 문장 넣기, Teil 2 단락 찾기, Teil 3 richtig·falsch·nicht im Text와 제목 고르기), Sprachbausteine 25–46 해설(근거 문장, 정답 이유, 함정, 어휘) |
| `erkN_hoeren.py` | Modelltest N의 Hören 47–74 해설(Teil 1 여덟 사람의 의견, Teil 2 라디오 방송, Teil 3 강연 메모), Schreiben(Thema 1·2), Sprechen(Teil 1A·1B, Teil 2) |
| `gemeinsam.py` | 모든 회차가 함께 쓰는 글: 시험 구성과 점수, Sprachbausteine 문법 분류, 쓰기 채점 기준과 요령, 말하기 진행·요령·표현 |
| `FORMAT.md` | 해설 데이터 형식과 쓰는 규칙 |
| `pdf-texte.py` | 시험지 PDF의 Hörtexte(25–30쪽)와 말하기 Musterlösungen(22–24쪽)을 `../data/mtN.json`의 `hoertexte`, `muster`에 넣습니다. **1–8회만 씁니다.** 9–20회의 `mtN.json`에는 두 칸이 원고에서 바로 들어가 있습니다. PDF에서 다시 읽으면 강연의 단락 나눔이 달라져 인용 검사가 멈출 수 있습니다. 6회도 2026.12.27에 고친 강연의 단락이 달라지므로, 1–8회에서 한두 줄만 바뀌었으면 `mtN.json`의 그 칸만 고칩니다 |
| `build.py` | 위 데이터와 `../data/mtN.json`을 합쳐 HTML 한 파일을 만듭니다 |
| `check.py` | 해설 글 속 인용, 어조, 인용 해석의 반말, 키와 개수, 쓰이지 않는 보기, 순서 설명을 살펴보는 점검 도구 |
| `style.css` | 해설 페이지 스타일(라이트·다크). 배점, 말하기 진행, 말하기 채점 기준 표는 핸드폰(640px 이하)에서 이름 아래로 쌓입니다. 표를 더하면 320px 폭에서도 화면보다 넓어지지 않는지 봅니다 |

## 다시 만들기

앱 폴더(`telc-c1-hs/`)에서 실행합니다. Pretendard 원본(`PretendardVariable.ttf`, https://github.com/orioncactus/pretendard)이 필요합니다. 페이지에 쓰인 글자만 골라 파일 안에 넣습니다.

```
python3 -I digital-src/erklaerung/pdf-texte.py . 1 2 3 4 5 6 7 8        # 1–8회의 PDF가 바뀌었을 때만
for n in $(seq 1 20); do python3 -I digital-src/erklaerung/build.py . $n PretendardVariable.ttf "telc C1 HS Modelltest $n 해설.html" web; done
python3 -I digital-src/erklaerung/check.py .
python3 digital-src/build-index.py
(cd .. && python3 tools/add-sprechen-links.py && python3 tools/add-paper-submit.py telc-c1-hs)
```

- 마지막 인자 `web`은 저장소용입니다. 오른쪽 위에 「Modelltest 1」(시험 페이지로 돌아가기) 버튼과 접속 집계 태그를 넣습니다. 빼면 학생에게 파일로 주는 오프라인판이 됩니다.
- `build.py`는 만들기 전에 해설의 정답을 `mtN.json`과 대조하고, Lesen·Hören 인용이 본문과 대본(`hoertexte`)에 그대로 있는지, Lesen 2에 정답 단락에서 가져온 인용이 있는지, Hören 1 인용을 그 사람이 말했는지, 쓰기 과제·Zitat·모범 답안 문단 수, 말하기 주제와 Zitat 수가 맞는지 확인합니다. 하나라도 다르면 멈춥니다.
- `check.py`는 멈추지 않고 의심스러운 곳만 알려 줍니다. 지금 1–20은 경고가 없습니다. 새 회차를 쓰면 경고가 없어질 때까지 고칩니다.
- `pdf-texte.py`가 넣는 `hoertexte`, `muster`는 해설만 씁니다. `build-digital.py`는 디지털 시험 화면에 이 두 칸을 넣지 않고, `validate.py`는 이 두 칸을 PDF와 대조하지 않습니다(`pdf-texte.py`가 PDF에서 바로 옮기기 때문입니다).
- `index.html`은 `build-index.py`가 만듭니다. 해설 파일(`telc C1 HS Modelltest N 해설.html`)이 앱 폴더에 있는 회차에만 Lösungsschlüssel 앞에 「해설」 버튼이 생깁니다.
