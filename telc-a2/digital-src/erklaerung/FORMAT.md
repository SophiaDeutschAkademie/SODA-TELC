# 해설 데이터 형식 (telc Deutsch A2)

Modelltest N의 해설은 파이썬 파일 세 개입니다. Modelltest 1의 `erk1_hoeren.py`, `erk1_lesen.py`, `erk1_schreiben.py`가 기준 예시입니다. 같은 변수, 같은 키, 같은 분량으로 씁니다. 근거 자료는 `../data/mtN.json`(지문, 문항, 정답, `skript`)과 PDF 23–24쪽 Kommentar입니다.

| 변수 | 머리 키 | 문항 키 |
|---|---|---|
| HOEREN1 | `intro, tip` | `no, ans`(mtN.json의 `answer` 그대로)`, ko`(메모 번역)`, basis, why, trap, vocab` |
| HOEREN2 | `intro, tip` | `no, ans, stko, basis, why, wrong{틀린 보기 두 개}, vocab` |
| HOEREN3 | `title, intro, tip, opts_ko{a–i}, unused` | `no, ans, basis, why, trap` |
| LESEN1 | `title, intro, tip` | `no, ans, stko, basis`(„층 이름 · 항목“)`, why, wrong` |
| LESEN2 | `title, intro, tip` | `no, ans`(R/F)`, stko, basis, why, vocab` |
| LESEN3 | `title, tip, unused` | `no, ans, stko, cond, basis, why, trap`. x이면 `basis`에 헷갈리기 쉬운 광고의 글을 넣고 `trap`에서 어느 광고인지 밝힙니다 |
| FORMULAR | `title, situation, tip, text_ko, vocab` | `no, ans, label_ko, basis, why, trap`(없으면 "") |
| EMAIL | `title, situation, points[[항목, 한국어, 쓸 수 있는 문장]]×4, traps[], structure[[구성, 예]], model_ko[](문단마다 하나), redemittel[[독일어, 한국어]]` | |
| SPRECHEN | `t1{task, points, redemittel}, t2{…}, t3{task, a, b, points, redemittel}` | |

- `basis`는 `[[원문 인용, 한국어 번역], …]`입니다. 원문은 한 글자도 바꾸지 않고 잘라 옵니다. 빌드가 확인합니다.
- `vocab`은 문항마다 세 개쯤, 명사는 관사와 복수형까지 적습니다(der Stuhl, ¨-e).

## 쓰는 말

- 설명은 합니다체로 씁니다. 친구나 가족에게 남긴 메시지, 대화, 친구에게 쓰는 이메일의 번역은 해요체, 가게나 기관의 안내와 방송의 번역은 합니다체입니다. 반말과 ‘~다’ 체는 쓰지 않습니다.
- 비유 없이 짧게 설명합니다. 문항마다 정답인 이유와 함정(왜 고르기 쉬운지, 왜 틀렸는지)을 둘 다 씁니다.
- 용어는 다른 급수의 해설과 같게 씁니다: 단어, 보기, 이유, 가격, 신청서, 이메일. 낱말, 선지, 까닭은 쓰지 않습니다.
- 독일어 인용은 „…“, 한국어 뜻풀이는 ‘…’입니다. 독일어를 문장 안에 쓸 때는 „…“라고 했으므로 …처럼 한국어 문장이 이어지게 씁니다. 인용 뒤에 쉼표만 찍고 끊지 않습니다.
- 조사는 독일어 단어를 읽는 소리에 맞춥니다(Decke에는, Rosinen(건포도)은).
- im dritten Stock은 한국식으로 4층입니다. 번역할 때 「4층(독일식으로는 3층)」처럼 알려 줍니다.
- ‘von Beruf’로 묻는 표현은 쓰지 않습니다.

## 검토

새 회차의 해설은 한국어를 세 번 검토합니다(2026.12.24 요청). 1) 독일어 원문과 뜻이 같은지, 설명이 맞는지 2) 한국어만 읽어서 자연스러운지, 용어가 같은지 3) 만들어진 페이지를 처음부터 끝까지 읽기. 그다음 `check.py`를 돌립니다.
