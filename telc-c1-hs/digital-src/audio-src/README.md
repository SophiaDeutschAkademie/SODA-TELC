# audio-src

telc C1 Hochschule 듣기 음원(MP3)을 만드는 원본입니다. 완성된 MP3는 `SODA-TELC-AUDIO`의 `telc-c1-hs/`에 있습니다. Modelltest 9–20을 이 스크립트로 만들었습니다(2026.12.25). 1–8회 음원은 앱 폴더에 있고 이 스크립트로 만든 것이 아닙니다.

| 파일 | 내용 |
|---|---|
| `besetzung.json` | 배역: 회차마다 목소리 12개 |
| `segmente.py`, `segmente.json` | `data/mtN.json`의 `hoertexte`에서 녹음 목록을 만듭니다 / 녹음 182개: 이름, 목소리, 읽는 글, 생성 번호, 크레딧 |
| `lesen.py` | 숫자, 연도, 약자를 읽는 낱말로 바꿉니다(화면과 PDF의 글은 그대로) |
| `holen.py` | 생성이 끝난 녹음을 내려받고 생성 번호를 `segmente.json`에 적습니다 |
| `pruefen.py`, `nachhoeren.py` | 녹음을 대본과 비교하고 말 속도, 쉼, 잡음, 크기를 잽니다 / 다르게 들린 곳만 다른 길이로 잘라 다시 듣습니다 |
| `schnitt.py` | 녹음을 자르고 붙여 회차마다 MP3 세 개를 만듭니다 |
| `raender.py` | 완성된 MP3에서 글마다 첫머리와 끝이 잘리지 않았는지 빠르게 확인합니다(한 회에 약 1분) |
| `endpruefung.py` | 완성된 MP3를 처음부터 끝까지 대본과 비교하고 크기와 쉼을 잽니다 |
| `klang.json` | 20회 Teil 2에 나오는 소리 두 개의 생성 번호 |
| `hoer.py` | 위 스크립트가 함께 쓰는 함수 |

## 재생 순서 (telc C1 Hochschule)

telc의 응시 안내(Tipps zum Prüfungsablauf)에 따르면 모든 글은 한 번만 나오고, 읽는 시간과 쉬는 시간은 모두 음원 안에 있으며, 듣기는 답을 옮겨 적는 5분까지 약 40분입니다. 순서와 문장은 이 안내, 공식 Übungstest의 대본, 1–8회 음원에 맞췄습니다.

| Teil | 순서 |
|---|---|
| 1 | 시험 이름 → 지시문 → 60초 → (「Sprecherin 1」 → 글 → 5초) × 8 |
| 2 | 지시문 → 3분 → 라디오 방송 |
| 3 | 지시문 → 60초 → 사회자 → 강연 → 사회자 → 「Sie haben jetzt fünf Minuten Zeit …」 → 5분 → 「Das ist das Ende des Prüfungsteils Hörverstehen.」 |

## 배경음

넣지 않습니다. 공식 대본에도 1–8회 음원에도 배경음, 시작 음악, 징 소리가 없습니다. 예외는 20회 Teil 2 하나입니다. 진행자가 방금 들린 코코넛 소리를 이야기하고, 초대 손님이 발소리를 들려주겠다고 말하기 때문에 그 두 소리만 들어 있습니다(말과 겹치지 않음).

## 정한 것

- 모든 목소리는 `eleven_v4`이고, 녹음마다 **한 번만** 생성합니다(`generations_count: 1`). 주인이 막은 목소리(9회 3번, 18회 1번과 강연)만 다른 목소리로 바꿔 만들었습니다. 글자당 0.5크레딧이고, 주인이 요금을 따로 정한 목소리 몇 개가 더 들어 열두 회에 약 143,900크레딧을 썼습니다. 추가 요금은 `estimate_only`에만 나오고 `segmente.json`의 `credits`에는 없습니다.
- 회차마다 목소리 12개(의견 8, 진행자, 손님, 강연 사회자, 강연자)이고, 같은 목소리를 두 번 쓰지 않았습니다(열두 회에 144개). 안내는 모든 telc 회차와 같은 Anneke입니다. 만든 녹음의 목소리 지문을 비교했더니 한 회차 안에는 같은 사람이 없습니다(가장 비슷한 쌍 0.59, 같은 목소리는 0.91 이상). 다른 회차끼리는 이름이 달라도 같은 사람으로 보이는 쌍이 있으니 새 회차의 배역을 정할 때 피합니다: Markus(10회 6번)–Vincent Berg(13회 6번) 0.91, Judith Maas(10회 손님)–Carla Blum(19회 진행자) 0.88, Mats(12회 6번)–Freddy Flow(14회 진행자) 0.86, Arthur(9회 8번)–Finn(20회 4번) 0.82, Eleonore(10회 사회자)–Anna Jung(11회 5번) 0.82. 외국 출신 화자(10회 4번 조지아, 11회 4번 타이완, 15회 3번 브라질)는 그 지역 억양이 조금 있는 목소리입니다.
- 진행자와 손님은 말차례를 ` [long pause] `로 이어 한 번에 녹음하고 `schnitt.py`가 대본에 맞춰 다시 나눕니다. 그래서 한 사람의 말투와 크기가 방송 내내 같습니다.
- 말 속도: 1–8회에서 잰 값(1분에 211–284음절) 안에 들도록, 의견 285, 방송 280, 강연 262음절보다 빠르면 그만큼 늦춥니다(최대 약 10 %).
- 크기: 글마다 −16 LUFS(최고점을 누른 뒤에 잽니다), 완성된 파일도 −16.0 LUFS, 최고점 −2 dBTP 아래. 한 사람이 말하는 동안 천천히 작아지거나 커지는 것도 고르게 맞춥니다(6초 단위, 최대 3 dB).
- 소리 다듬기: 바탕 잡음이 −66 dBFS 안팎부터인 녹음은 잡음만 낮추고, 높은 소리가 적어 답답하게 들리는 목소리는 3.5 kHz 위를 최대 4.5 dB 올립니다. 글 안의 쉼은 1.05초를 넘지 않게 줄입니다.
- 형식: MP3 128 kbps, 모노, 44.1 kHz. 한 회에 약 34 MB.

## 새 회차 만들기

1. `besetzung.json`에 배역을 넣고 `python3 segmente.py 21`을 실행합니다. 안내(`ansagen`, `nummern`)는 다시 만들지 않습니다.
2. ElevenLabs flow `FKWTEa8rIajPRuLOpzoF`에서 녹음마다 노드에 글과 목소리를 넣고 한 번씩 실행합니다. 진행자, 손님, 강연의 긴 글은 목록 노드에 넣어 연결합니다. 결과(`creative_get_flow_run_status`)를 파일로 저장합니다.
3. 작업 폴더에서 `holen.py <결과 파일>`을 실행하면 `roh/<이름>.mp3`가 생깁니다. 안내 녹음도 생성 번호로 내려받아 함께 둡니다.
4. `pruefen.py 21` → `nachhoeren.py 21` → `schnitt.py 21` → `raender.py 21.1 21.2 21.3` → `endpruefung.py 21.1 21.2 21.3` 순서로 실행합니다. 결과는 `fertig/`에 생깁니다.
5. `wortpruefung.py <MP3 폴더> 21.1 21.2 21.3`으로 완성된 파일을 대본과 낱말마다 비교합니다(아래 참고). 정말 잘못 읽은 곳이 있으면 고칩니다.
6. MP3를 음원 저장소에 올리고 `../in-arbeit/README.md`의 순서를 따릅니다.

`ffmpeg`, `numpy`와 무료 인식기 sherpa-onnx가 필요합니다. 인식기 폴더를 환경 변수 `SHERPA`, 모델(`sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`) 폴더를 `SHERPA_MODELL`에 넣습니다. 녹음 파일은 저장소에 올리지 않습니다. 생성 번호(`gen`)로 ElevenLabs에서 다시 내려받을 수 있습니다(크레딧이 들지 않음).

## 완성된 파일을 대본과 비교하기 (2026-12-25)

`wortpruefung.py`는 완성된 MP3를 크레딧 없이 대본과 비교합니다. 한 파일에 약 2분 걸립니다. Parakeet이 다르게 들은 곳만 다른 구간으로 세 번, Whisper turbo로 두 번, 그래도 다르면 다른 인식기 세 개로 다시 듣습니다. 다섯 인식기가 똑같이 다르게 들으면 정말 잘못 읽은 것입니다. `II.`과 `der Zweite`, `§`와 `Paragraf`처럼 적는 법만 다른 곳도 나오니 읽고 판단합니다. 억양과 낱말의 강세는 이 방법으로 알 수 없습니다.

모델은 https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models 에 있습니다. `SHERPA_WHISPER`에는 `sherpa-onnx-whisper-turbo` 폴더를, `SHERPA_DREI`에는 `sherpa-onnx-nemo-fast-conformer-ctc-en-de-es-fr-14288-int8`, `sherpa-onnx-streaming-zipformer-de-kroko-2025-08-06`, `sherpa-onnx-nemo-canary-180m-flash-en-es-de-fr-int8`을 푼 폴더를 넣습니다.

9–20회 파일 36개(41,372낱말)를 이렇게 확인했습니다. 잘못 읽은 곳은 세 곳입니다.

| 파일 | 때 | 대본 | 읽은 말 | 처리 |
|---|---|---|---|---|
| 15.1, 여덟 번째 사람 | 8:18 | Man sieht **darauf** vierzig Herren | dann auf | 고침 |
| 20.1, 세 번째 사람 | 4:02 | in der Tür **geirrt** | beirrt | 고침 |
| 9.2, 진행자 | 5:10 | **Das** klingt nach einem bedauerlichen Schaden | Es | 뜻과 문법이 맞아 그대로 둠 |

두 곳은 `wortersatz.py`로 고쳤습니다. 같은 녹음의 다른 문장에 있는 바른 소리를 넣어서 목소리와 크기가 같고, 파일의 길이도 그대로입니다. **`schnitt.py`로 15회나 20회를 다시 만들면 고친 곳이 사라지므로 `wortersatz.py`를 다시 실행합니다.**
