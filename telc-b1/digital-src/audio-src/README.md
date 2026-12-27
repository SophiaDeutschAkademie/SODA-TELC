# audio-src

telc B1 듣기 음원(MP3)을 만드는 원본입니다. 완성된 MP3는 `SODA-TELC-AUDIO`의 `telc-b1/`에 있습니다. Modelltest 9·10을 이 스크립트로 만들었습니다(2026.12.25). 1–8회 음원은 앱 폴더에 있고 이 스크립트로 만든 것이 아닙니다. 2026.12.27에 1–5회는 문장을 잘라 줄였고, 7–9회는 글 몇 개를 새로 녹음해 넣었습니다(아래 「2026.12.27에 고친 것」).

| 파일 | 내용 |
|---|---|
| `segmente.py` | 배역(목소리 번호)과 숫자를 낱말로 바꾸는 목록. PDF의 글 원본(`content.py`)으로 `segmente.json`을 채웁니다 |
| `segmente.json` | 녹음 조각 66개: 이름, 목소리, 읽는 글, ElevenLabs 노드와 생성 번호, 문장이 끝나는 때 |
| `holen.py` | 생성이 끝난 조각을 내려받고 생성 번호와 문장 끝을 `segmente.json`에 적습니다 |
| `pruefen.py` | 내려받은 조각을 대본과 비교하고 말 속도, 쉼, 잡음, 크기를 잽니다 |
| `klang.py`, `klang.json` | 장면마다 배경음과 신호음을 정해 목소리 밑에 섞습니다 / 소리 15개의 생성 번호(이름이 `-2`로 끝나는 네 개는 2026.12.27에 9회 Teil 3을 고치며 새로 만든 것) |
| `schnitt.py` | 조각을 자르고 붙여 회차마다 MP3 세 개를 만듭니다 |
| `endpruefung.py` | 완성된 MP3를 처음부터 끝까지 대본과 비교하고 크기와 쉼을 잽니다 |
| `hoer.py` | 위 스크립트가 함께 쓰는 함수 |

## 재생 순서 (telc B1)

공식 음원은 들을 수 없어서, telc가 공개한 문제지·대본과 핸드북에 적힌 방식을 따랐습니다. Teil 1은 한 번, Teil 2와 Teil 3은 두 번 나오고, 읽는 시간과 쉬는 시간은 모두 음원 안에 있습니다.

| Teil | 순서 |
|---|---|
| 1 | 지시문 → 30초 → 진행자 → (번호 → 글 한 번 → 8초) × 5 → 「Ende von Teil eins.」 |
| 2 | 지시문 → 60초 → 대화 → 8초 → 「Sie hören das Gespräch jetzt noch einmal.」 → 대화 → 15초 → 「Ende von Teil zwei.」 |
| 3 | 지시문 → (번호 → 10초 → 글 → 3.5초 → 「Sie hören jetzt den Text noch einmal.」 → 글 → 9초) × 5 → 「Ende von Teil drei.」 → 「Ende des Testteils Hörverstehen.」 → 징 소리 |

## 정한 것

- 모든 목소리는 `eleven_v4`입니다. 조각마다 **한 번만** 생성하고(`generations_count: 1`), 잘못 읽은 조각만 다시 만듭니다. 글자당 0.5크레딧, 두 회차에 약 9,570크레딧(소리 약 220 포함)이 들었습니다.
- 한 회차에 목소리 13개, 모두 다른 사람입니다. 앞 회차의 목소리도 다시 쓰지 않습니다. 안내는 모든 회차에서 Anneke입니다. 이름이 달라도 같은 사람인 목소리가 있습니다: Taron = Tilmann Roth = Keno = Hinnerk = Benni, Tim Talker = Henrik Brenner = Axel Jones, Peter = Georg Meister = Thomas Hotline.
- v4는 1분에 250–320음절로 B1에는 빠릅니다. Teil 1의 글과 Teil 3에는 글 앞에 `[slowly]`를 붙이고(약 10 % 느려짐), `schnitt.py`가 글 252, 방송·전화 246, 대화 268, 진행자 262음절보다 빠르면 최대 17 %까지 늦추고 문장 사이 쉼을 0.48–0.60초보다 짧지 않게 합니다. `[relaxed, unhurried]`는 효과가 없었습니다.
- 크기: 글마다 −16 LUFS, 완성된 파일도 −16.0 LUFS, 최고점 −2 dBTP 아래.
- 배경음은 장면에 맞게 직접 정합니다. 말소리보다 약 20 dB 작고(Teil 1 거리 소리는 약 26 dB), 알아들을 수 있는 말이 섞인 소리와 정답을 알려 주는 소리는 쓰지 않습니다. Teil 2(스튜디오 대화)에는 넣지 않습니다.
- `schnitt.py N --ohne-klang`을 쓰면 배경음과 신호음 없이 목소리만으로 만듭니다(크레딧이 들지 않음).

## 회차별 소리

| 회차 | Teil 1 글 | 56 | 57 | 58 | 59 | 60 |
|---|---|---|---|---|---|---|
| 9 | 시내 거리 | 체육관, 안내 징 세 음 | 메일박스 신호음, 사무실 | 극장 객석, 낮은 징 두 번 | 전화 연결음 | 라디오 배경 음악 |
| 10 | 구시가지 | 관광버스 엔진, 마이크 켜는 소리 | 메일박스 신호음, 호텔 로비 | 유스호스텔 식당, 안내 징 두 음 | 전화 연결음 | 카니발 취주악(말 앞뒤에만) |

소리 파일과 녹음 조각은 저장소에 올리지 않습니다. `klang.json`과 `segmente.json`의 번호(`gen`)로 ElevenLabs에서 다시 내려받을 수 있습니다(크레딧이 들지 않음).

## 2026.12.27에 고친 것

**1–5회 (분량).** 듣기 글이 공식 문제보다 길어서 문장을 골라 잘라 냈습니다. 새로 녹음하지 않았고 문항과 정답도 그대로입니다. 잘라 낸 자리(초)와 스크립트는 비공개 저장소 `SODA-Modelltest-QUELLEN`의 `telc-b1/1-5/`에 있습니다.

**7–9회 (문장 난도).** 관계문과 부문장이 많은 글만 쉽게 고쳐 새로 녹음하고, 완성된 MP3에서 그 글만 바꿨습니다. 안내, 번호, 쉬는 시간, 바꾸지 않은 글은 옛 파일의 것입니다.

| 파일 | 새로 녹음한 글 |
|---|---|
| 7.3 | 56–60번 |
| 8.1 | 41–45번 |
| 9.2 | 대화의 7 · 14 · 15 · 16번째 말(두 번 나오는 곳 모두) |
| 9.3 | 56–60번 |

- 녹음 19개는 모두 전과 같은 목소리의 `eleven_v4`이고 flow `51h4AEpupFWuIEHbdcCc`에 있습니다(소리 네 개 포함 약 3,840크레딧). 9회의 번호는 `segmente.json`에 있고, 7 · 8회의 번호는 아래와 같습니다.
- 7회: 56 `uL1RR9c64QXLYsNsUrwQ`, 57 `MLstagByFQPTnwykdzTf`, 58 `AF4HWSc4vJpL3enTIhOX`, 59 `fEEWmflzOGPe9SMQGH1m`, 60 `B3RdxmkiOAoNO3fbc3sO`
- 8회: 41 `siRz21iRtOROs6yGdi4q`, 42 `jLE1U9H2JCWznHgHoBLV`, 43 `3MPiju47Bzm9ToRlTNun`, 44 `FrfIKaholdQowaZEB1YO`, 45 `hfavQCJv09fGmmM6aIi9`
- 완성된 파일의 글 몇 개만 바꾸는 스크립트(`tb1.py`)는 `SODA-Modelltest-QUELLEN`의 `gemeinsam/ton-einsetzen/`에 있습니다. 9회를 만들 때 쓴 옛 flow는 이날 열리지 않아서, 처음부터 다시 만들지 않고 이 방법을 썼습니다. **`schnitt.py 9`로 9회를 다시 만들려면 9회의 모든 녹음을 먼저 내려받을 수 있어야 합니다.**

## 새 회차 만들기

1. `segmente.py`의 `STIMMEN`에 회차를 넣고 `python3 segmente.py 11=<폴더>/content.py`를 실행합니다. 새로 만들 조각과 글자 수가 나옵니다. 안내(`a1`–`a3`, `n1`, `n3`, `w`, `e`)는 다시 만들지 않습니다.
2. ElevenLabs flow `GZ8jAopLSFn3aUAlYdtP`에 조각마다 노드를 만들고(`eleven_v4`, `language_code: de`) 먼저 `estimate_only`로 값을 본 뒤 한 번씩 실행합니다. 결과(`creative_get_flow_run_status`)를 파일로 저장합니다.
3. 작업 폴더에서 `holen.py <결과 파일>`을 실행하면 `roh/<이름>.mp3`가 생깁니다. 안내 조각도 생성 번호로 내려받아 함께 둡니다.
4. `klang.py`의 `szene`에 회차의 장면을, `schnitt.py`의 `WIRKUNG`에 전화·확성기·라디오 음질을 넣습니다. 없는 소리만 새로 만들고, 무료 인식기로 낱말이 들리지 않는지 확인합니다. 소리는 `klang/<이름>.mp3`로 둡니다.
5. 작업 폴더에서 `pruefen.py 11` → `schnitt.py 11` → `endpruefung.py 11.1 11.2 11.3` 순서로 실행합니다. 결과는 `fertig/`에 생깁니다.
6. MP3를 음원 저장소에 올리고 `../in-arbeit/README.md`의 순서를 따릅니다.

`ffmpeg`, `numpy`, `scipy`와 무료 인식기 sherpa-onnx가 필요합니다. 인식기 폴더를 환경 변수 `SHERPA`, 모델(`sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`) 폴더를 `SHERPA_MODELL`에 넣습니다.
