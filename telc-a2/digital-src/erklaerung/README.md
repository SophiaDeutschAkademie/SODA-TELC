# erklaerung

Modelltest별 해설 페이지(`telc A2 Modelltest N 해설.html`)의 원본입니다. Modelltest 1–5가 있습니다. 데이터 형식과 쓰는 규칙은 `FORMAT.md`에 있습니다.

| 파일 | 내용 |
|---|---|
| `erkN_hoeren.py` | Hören 1–15 해설(메모 번역, 근거 문장, 정답 이유, 함정, 어휘) |
| `erkN_lesen.py` | Lesen 1–15 해설 |
| `erkN_schreiben.py` | Schreiben Teil 1 신청서, Teil 2 이메일, Sprechen 1–3 해설과 표현 |
| `style.css` | 해설 페이지 스타일(라이트·다크). telc B1 해설과 같고 메모, 안내판, 신청서 부분만 더했습니다 |
| `build.py` | 위 데이터와 `../data/mtN.json`을 합쳐 HTML 한 파일을 만듭니다 |
| `check.py` | 어조, 인용, 조사, 번역이 회차마다 같은지 점검합니다(멈추지 않고 알려만 줍니다) |

## 다시 만들기

이 앱 폴더(`telc-a2/`)에서 실행합니다. Pretendard 원본(`PretendardVariable.ttf`, https://github.com/orioncactus/pretendard)이 필요합니다. 페이지에 쓰인 글자만 골라 파일 안에 넣습니다.

```
python3 -I digital-src/erklaerung/check.py .
for n in 1 2 3 4 5; do python3 -I digital-src/erklaerung/build.py . $n PretendardVariable.ttf "telc A2 Modelltest $n 해설.html" web; done
python3 digital-src/build-digital.py && python3 digital-src/build-index.py && (cd .. && python3 tools/add-paper-submit.py telc-a2)
```

- 마지막 인자 `web`은 저장소용입니다. 오른쪽 위에 「Modelltest 1」(시험 페이지로 돌아가기) 버튼과 접속 집계 태그를 넣습니다. 빼면 학생에게 파일로 주는 오프라인판이 됩니다.
- `build.py`는 해설의 정답을 `mtN.json`과 대조하고, 근거 인용이 지문과 대본에 그대로 있는지 확인합니다. 하나라도 다르면 멈춥니다.
