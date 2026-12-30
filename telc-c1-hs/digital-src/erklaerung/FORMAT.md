# 해설 데이터 형식 — telc Deutsch C1 Hochschule (erkN_lesen.py, erkN_hoeren.py)

C1 Hochschule 해설은 이 폴더의 `build.py`로 만듭니다. 쓰는 규칙은 telc B1·B2와 Goethe B2 해설을 따르고, C1 Hochschule 시험 구성에 맞게 바꾼 점만 다릅니다. **Modelltest 1의 `erk1_lesen.py`, `erk1_hoeren.py`가 기준 예시입니다. 같은 변수, 같은 키, 같은 분량과 어조로 씁니다.**

## 근거 자료 (앱 폴더 `telc-c1-hs/`)

| 자료 | 위치 |
|---|---|
| 문제, 본문, 정답, 쓰기 과제와 모범 답안, 말하기 과제 | `digital-src/data/mtN.json` (`lesen`, `hoeren`, `schreiben`, `muendlich`) |
| Hörtexte(듣기 대본) | `mtN.json`의 `hoertexte` (시험지 25–30쪽) |
| 말하기 모범 예시(Präsentation, Zusammenfassung, Diskussion) | `mtN.json`의 `muster` (시험지 Musterlösungen) |
| Kommentar für Lehrende(문항별 근거, 오답 이유, 채점 기준, 쓰기의 흔한 약점) | 시험지 31–34쪽 — `pdftotext -layout -f 31 -l 34 "telc C1 HS Modelltest N.pdf" -`로 읽습니다 |

`hoertexte`, `muster`는 `pdf-texte.py`가 PDF에서 옮겨 넣습니다(`pdftotext -layout`, 줄 끝 하이픈은 다음 줄이 소문자로 시작할 때만 없앰). **정답은 mtN.json이 기준**이고 Kommentar와 어긋나면 보고합니다. Kommentar 끝의 분량 점검(Umfangskontrolle), 보기 길이 점검, 어학 검토 다섯 단계는 출제자용 기록이라 해설에 옮기지 않습니다. 어느 보기가 가장 긴지도 쓰지 않습니다.

## erkN_lesen.py

```python
LESEN1 = {"intro": "기사 요약", "tip": "푸는 요령", "unused": "남는 두 문장과 그 이유",          # 1–6, 문장 a–h(예시 z)
          "items": [{"no": "1", "ans": "e", "stko": "넣는 문장 번역", "basis": [["빈칸 앞 문장", "해석"], ["빈칸 뒤 문장", "해석"]],
                     "why": "대명사·연결어가 앞뒤의 무엇을 받는지", "trap": "(없으면 \"\")", "vocab": [["독일어", "한국어"], … 2개]}, …]}
LESEN2 = {"intro": "글 요약", "tip": "…", "sections": {"a": "단락 a 요약", …, "e": "…"}, "note": "단락이 몇 번 쓰이는지(있으면)",   # 7–12
          "items": [{"no": "7", "ans": "c", "stko": "어느 단락에서 … (문항 번역)", "basis": [["정답 단락 인용", "해석"]], "why": "바꿔 말한 곳",
                     "trap": "고르기 쉬운 다른 단락(없으면 \"\")", "vocab": [… 2개]}, …]}
LESEN3 = {"intro": "기사 요약(단락 흐름)", "tip": "…",                                                # 13–23, r / f / n(–)
          "items": [{"no": "13", "ans": "f", "stko": "문장 번역", "basis": [["기사 인용", "해석"]], "why": "…", "trap": "…", "vocab": [… 2개]}, …],
          "headline": {"no": "24", "ans": "b", "stko": "지시문 번역", "ko": {"a": "제목 번역", "b": …, "c": …},
                       "why": "…", "wrong": {"a": "…", "c": "…"}}}
SB = {"intro": "글 요약", "tip": "…",                                                                # 25–46, a–d
      "items": [{"no": "25", "ans": "d", "topic": "관계대명사", "ko": "정답을 넣은 문장의 번역",
                 "why": "문법 규칙", "wrong": {"a": "…", "b": "…", "c": "…"}}, …]}
```

- 인용은 원문을 한 글자도 바꾸지 않고 잘라 옵니다(따옴표 „ “, 줄표 –, 숫자 표기 포함). 문장 일부만 잘라도 됩니다. 빌드가 확인합니다.
  - Lesen 1은 기사(빈칸 표시 `{{n}}`이 없는 부분)나 보기 문장에서 자릅니다. 보통 빈칸 앞 문장과 뒤 문장을 하나씩 인용합니다. 빈칸이 단락 끝이면 앞 문장만 인용합니다.
  - Lesen 2는 한 단락 안에서 자르고, 정답 단락에서 가져온 인용이 하나 이상 있어야 합니다. `sections`의 글자는 단락 글자(a–e)와 같아야 합니다.
  - Lesen 3 `ans`는 mtN.json처럼 `r`, `f`, `n`이고 화면에는 r, f, –로 나옵니다. –(n) 문항은 가장 가까운 내용을 인용하고, `why`에 기사가 무엇을 말하지 않는지 씁니다.
- Sprachbausteine 문장은 빌드가 본문에서 자동으로 잘라 냅니다(서수 „29.“와 줄임말 뒤에서는 나누지 않음). `ko`는 그 문장(정답을 넣은 상태)의 번역입니다. 한 문장에 빈칸이 둘 이상이면 첫 문항에만 `ko`를 쓰고 나머지는 `"ko": ""`로 둡니다. `topic`은 `gemeinsam.SB_TOPICS` 가운데 하나이고, Kommentar의 분류(Relativpronomen, Konjunktionen …)를 따릅니다.
- `stko`: Lesen 1은 넣는 문장을, Lesen 2는 „In welchem Abschnitt …“를 포함한 문항을(번역에도 …), Lesen 3은 문장을 번역합니다.
- `vocab`은 Lesen 1·2·3 모두 2개입니다. 명사는 관사와 복수형(die Kluft, Klüfte), 전치사 짝은 + Akk./+ Dat.
- `unused`는 쓰이지 않는 보기의 글자를 모두 말하고, 왜 고르기 쉬운지와 왜 맞지 않는지를 씁니다. 예시 문항(0번)은 해설하지 않습니다.

## erkN_hoeren.py

```python
HOEREN1 = {"intro": "주제와 여덟 사람 소개", "tip": "…", "unused": "남는 두 의견과 그 이유",      # 47–54, 의견 a–j, 한 번
           "statements_ko": {"a": "의견 번역", …, "j": "…"},
           "items": [{"no": "47", "ans": "f", "summary": "그 사람이 누구이고 무엇을 말하는지 한두 문장",
                      "basis": [["그 사람의 말 인용", "해석"]], "why": "…", "trap": "(없으면 \"\")"}, …]}
HOEREN2 = {"title": "라디오 인터뷰 · …", "intro": "…", "tip": "…",                             # 55–64, a/b/c, 한 번
           "items": [{"no": "55", "ans": "a", "stko": "줄기 번역 …", "basis": [...], "why": "…", "wrong": {"b": "…", "c": "…"}}, …]}
HOEREN3 = {"title": "강연 · „…“", "intro": "…", "tip": "…",                                    # 65–74, 슬라이드 메모, 한 번
           "items": [{"no": "65", "stko": "슬라이드 줄 번역", "ko": "모범 답의 뜻", "accept": "Kommentar의 채점 안내(있으면)",
                      "basis": [["강연 인용", "해석"]], "why": "…"}, …]}
SCHREIBEN = {"traps": ["이 회차 Kommentar가 꼽은 약점", …],
             "themes": [{"title": "짧은 한국어 제목", "situation": "상황, 글의 종류(Erörtern / Stellung nehmen …), 독자",
                         "task_ko": ["과제 문단별 번역", …], "quotes_ko": ["Zitat 번역", "…"], "quotes_use": ["Zitat를 글에 넣는 방법", "…"],
                         "hint_ko": "모범 답안 아래 Aufbau·Sprachliche Mittel·Umfang 번역",
                         "lp": ["도입", "입장 1 · Zitat 1", …], "model_ko": ["모범 답안 문단별 번역", …],
                         "redemittel": [["독일어", "한국어"], …]}, … 2개]}
SPRECHEN = {
  "t1": {"themen": [{"title": "짧은 한국어 제목", "ko": "과제 문장 번역", "ideas": [["독일어 예문", "한국어"], … 3–4개]}, … 6개],
         "points": ["이 회차에만 해당하는 요령(없으면 키를 빼도 됨)"],
         "muster": "모범 발표 요약", "zus_muster": "모범 요약·질문 요약(호칭 du/Sie 포함)"},
  "t2": {"zitate": [{"ko": "Zitat 번역", "deutung": "뜻 풀이와 토론 방향",
                     "pro": [["동의하는 쪽 근거", "한국어"], … 2개], "contra": [["반대하거나 제한하는 쪽 근거", "한국어"], … 2개]}],   # 시험지처럼 하나
         "points": [...], "muster": "모범 토론 요약(호칭 포함)"}}
```

- Hören 인용은 `hoertexte`에서 그대로 자릅니다. Hören 1은 **그 문항의 화자(Sprecherin 1 …)의 말 안에서** 자릅니다. 다른 화자의 말을 대조로 인용하려면 셋째 칸에 그 화자를 적습니다(`["…", "해석", "Sprecher 4"]`). Hören 2는 한 사람의 발화 하나 안에서, Hören 3은 강연의 한 문단 안에서 자릅니다. 화면에는 인용 앞에 말한 사람이 자동으로 붙습니다.
- Hören 3의 모범 답은 mtN.json의 `solution`(시험지 20쪽)이 카드에 그대로 나옵니다. `ko`는 그 뜻이고, `accept`에는 Kommentar가 따로 밝힌 채점 기준(예: 세 가지 가운데 두 가지면 정답, 다른 표현도 정답)을 적습니다.
- `tip`에 ‘문항 순서와 … 순서가 같다’, ‘…순서대로 나옵니다’라고 쓰면 `check.py`가 실제 인용 위치와 대조합니다.
- 쓰기: `task_ko`는 과제 문단 수, `quotes_ko`·`quotes_use`는 Zitat 수, `model_ko`·`lp`는 모범 답안 문단 수와 같아야 합니다(빌드가 확인). `lp`는 문단의 역할을 짧게 적습니다.
- 말하기: `themen`은 시험지 순서(A Thema 1, A Thema 2, B Thema 1, B Thema 2, C Thema 1, C Thema 2), `zitate`에는 시험지의 Zitat 하나만 씁니다(실제 시험에서는 응시자 두 사람에게 하나를 줍니다). 모범 토론도 그 Zitat를 다룹니다. 한국 학습자가 바로 쓸 수 있게 „In Korea …“ 예문을 회차마다 하나쯤 넣습니다.
- 말하기의 고정된 진행 순서, 공통 요령·표현, 채점 기준과 쓰기 채점 기준, 시험 구성과 점수는 `gemeinsam.py`에 있고 모든 회차가 함께 씁니다. 회차 파일에는 그 시험에만 해당하는 내용을 씁니다.

## 쓰는 말

- 한국어 설명은 **합니다체**입니다. 반말과 ‘~다’ 체는 쓰지 않습니다(어휘 뜻풀이는 사전형 가능). 비유 없이 직접 설명합니다.
- 번역: 문항 문장(`stko`, `statements_ko`, 제목 `ko`), Sprachbausteine 문장(`ko`), 기사, 강연, 과제와 Zitat, 모범 답안은 합니다체. Hören 1의 의견 말하기, 인터뷰의 진행자와 손님의 말, 친구·동료끼리의 대화는 해요체입니다. **du로 말하는 대화도 반말로 옮기지 않고 해요체로 옮깁니다**(`check.py`가 확인). 문장 일부만 인용했으면 해석 끝에 …를 붙입니다.
- 문법 용어는 한국어로(2격, 3격, 4격, 관계대명사, 접속법 1식·2식, 분리동사, 부문장), 필요하면 괄호에 독일어.
- 한국어 안의 강조·뜻풀이 따옴표는 ‘…’(U+2018, U+2019). 독일어 인용은 „…“이고 **원문이나 문항·보기·모범 답안에 있는 말만** „…“로 씁니다(`check.py`가 확인). 문법 틀이나 직접 만든 독일어 예(jemandem etwas vorwerfen, weil …)는 따옴표 없이 씁니다. `‚`(낮은 따옴표)는 쓰지 않습니다.
- `why`는 문항·보기의 어느 말이 본문·대본의 어느 말과 같거나 다른지 짚습니다(바꿔 말하기, 숫자, 부정, ‘A가 아니라 B’, nur/erst/kaum, 접속법).
- 함정(`trap`, `wrong`)은 **왜 그 보기를 고르기 쉬운지와 왜 틀렸는지**를 원문 근거와 함께 씁니다. Kommentar를 참고하되 그대로 옮기지 말고 학생에게 풀어서 설명합니다.
- 말하기·쓰기 예문에 ‘von Beruf’ 표현은 쓰지 않습니다. 직업은 „Was machen Sie beruflich?“로 묻습니다.

## 확인

```
cd telc-c1-hs
python3 -I digital-src/erklaerung/build.py . N <PretendardVariable.ttf> /tmp/check.html
python3 -I digital-src/erklaerung/check.py . N
```

`build.py`는 정답, 인용, Lesen 2의 정답 단락 인용, Hören 1의 화자, Sprachbausteine 문장과 번역, 쓰기 문단 수, 말하기 주제·Zitat 수를 검사하고 어긋나면 멈춥니다. `check.py`는 해설 글 속의 „…“ 인용이 원문에 있는지, 어조가 섞였는지, 인용 해석에 반말이 있는지, 키와 개수가 맞는지 살펴보고 의심스러운 곳을 알려 줍니다(사람이 읽고 판단합니다).
