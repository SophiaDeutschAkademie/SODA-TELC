# audio-src

telc A2 듣기 음원(MP3)을 만드는 원본입니다. 완성된 MP3는 `SODA-TELC-AUDIO`의 `telc-a2/`에 있습니다. Modelltest 1–5를 이 스크립트로 만들었습니다(2026.12.24).

| 파일 | 내용 |
|---|---|
| `segmente.py` | 배역(목소리 번호)과 숫자를 낱말로 푸는 목록. `../data/mtN.json`의 대본으로 `segmente.json`을 채웁니다 |
| `segmente.json` | 녹음 조각 168개: 이름, 목소리, 읽는 글, ElevenLabs 노드와 생성 번호 |
| `pruefen.py` | 내려받은 조각을 대본과 비교하고 말 속도와 쉼을 잽니다 |
| `schnitt.py` | 조각을 잘라 붙여 회차마다 MP3 세 개를 만듭니다 |
| `endpruefung.py` | 완성된 MP3의 순서, 되풀이, 쉼, 글을 대본과 비교합니다 |
| `hoer.py` | 위 스크립트가 함께 쓰는 함수 |

## 정한 것 (2026.12.24 요청)

- 조각마다 **한 번만** 생성합니다(`generations_count: 1`). 잘못 읽은 조각만 다시 만듭니다. 글자당 0.5크레딧, 다섯 회차에 11,693.5크레딧이었습니다.
- 배경음은 본 시험 음원에 있을 때만, 상황에 맞는 것으로 넣습니다. telc의 공개 시험 설명에는 배경음 이야기가 없어서 넣지 않았습니다. 공식 음원과는 아직 비교하지 못했습니다.
- 목소리는 상황에 맞춥니다. Teil 1은 전화, Teil 2는 라디오, Teil 3은 그대로(전화 대화이면 상대방만 전화 음질).
- 말 속도는 바꾸지 않습니다. 문장 사이의 쉼만 0.70초(Teil 1), 0.65초(Teil 2), 0.50초(Teil 3)보다 짧으면 늘립니다.

## 새 회차 만들기

1. `segmente.py`의 `STIMMEN`과 `ALS_WORT`에 회차를 넣습니다. 한 회차 안의 목소리 14개는 모두 다르고, 남녀는 PDF 22쪽과 같아야 합니다. `python3 segmente.py 6`을 실행하면 새로 만들 조각과 글자 수가 나옵니다. 안내(`A-…`)는 다시 만들지 않습니다.
2. ElevenLabs flow `SaDIobq4WdkkgjDKrpn6`에 조각마다 노드를 만들고(`eleven_v4`, `language_code: de`, MP3 44.1 kHz 128 kbps) 한 번에 20개까지 실행합니다. 먼저 `estimate_only`로 값을 봅니다.
3. 작업 폴더의 `roh/`에 `<이름>.mp3`로 내려받습니다. 안내 조각 `A-….mp3` 8개도 생성 번호로 내려받아 함께 둡니다.
4. 작업 폴더에서 `pruefen.py 6-` → `schnitt.py 6` → `endpruefung.py 6.1 6.2 6.3` 순서로 실행합니다. 결과는 `fertig/`에 생깁니다.
5. 길이를 프로젝트 문서 `claude/telc-A2-build.py`의 `AUDIO`에 적고 PDF를 다시 만든 다음, MP3를 음원 저장소에 올리고 `../README.md`의 순서를 따릅니다.

`ffmpeg`, `numpy`와 무료 인식기 sherpa-onnx가 필요합니다. 인식기 폴더를 환경 변수 `SHERPA`, 모델(`sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8`) 폴더를 `SHERPA_MODELL`에 넣습니다.
