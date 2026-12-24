# data/mtN.json 형식 (telc Deutsch A2)

회차마다 파일 하나, UTF-8. 글은 PDF(`telc A2 Modelltest N.pdf`)와 한 글자도 다르지 않게 옮깁니다. `python3 digital-src/validate.py N`이 `OK`를 낼 때까지 고칩니다.

| PDF 쪽 | 내용 | PDF 쪽 | 내용 |
|---|---|---|---|
| 1 | 표지, 시험 구성 | 13 / 14 / 15–16 | Sprechen Teil 1 / 2 / 3(A, B) |
| 2 / 3 / 4 | Hören Teil 1 / 2 / 3 | 17 | Antwortbogen |
| 5 / 6–7 / 8–9 | Lesen Teil 1 / 2 / 3 | 18 | Lösungsschlüssel |
| 10–11 / 12 | Schreiben Teil 1 / 2 | 19 / 20 / 21–22 / 23–24 | Musterlösungen / 말하기 예시 / Hörtexte / Kommentar |

```json
{
  "id": 1,
  "hoeren": {
    "t1": { "instruction": "", "example": {문항}, "items": [ { "no": "1", "head": "메모 제목", "pre": "빈칸 앞", "post": "빈칸 뒤", "answer": "Stühle", "accept": ["Stühle", "vier Stühle"], "exact": false } ] },
    "t2": { "instruction": "", "example": {문항}, "items": [ { "no": "6", "stem": "", "options": { "a": "", "b": "", "c": "" }, "answer": "b" } ] },
    "t3": { "instruction": "", "setting": "상황 문장", "lead": "질문", "options": { "a": "", … "i": "" }, "example": { "no": "0", "name": "", "answer": "h" }, "items": [ { "no": "11", "name": "Judit", "answer": "i" } ] }
  },
  "lesen": {
    "t1": { "instruction": "", "board": { "title": "", "sub": "", "rows": [ { "floor": "1. Stock", "items": [""] } ] }, "example": {t2와 같은 꼴}, "items": [ 1–5 ] },
    "t2": { "instruction": "", "form": "글의 종류", "paper": "신문 이름", "rubric": "", "title": "", "paragraphs": [""], "image": "img/mt1-lesen2.webp", "imageAlt": "", "square": false, "example": { "no": "0", "text": "", "answer": "R" }, "items": [ 6–10, "answer": "R" 또는 "F" ] },
    "t3": { "instruction": "", "theme": "", "look": "모양 이름", "ads": [ { "letter": "a", "head": "", "tag": "", "body": "", "foot": "", "image": "img/mt1-a.webp" } ], "example": {…}, "items": [ 11–15, "answer": "a"–"h" 또는 "x" ] }
  },
  "schreiben": {
    "t1": { "intro": ["", ""], "docs": { "id": { "title": "Ausweis", "rows": [["Familienname", ""]] }, "photo": "img/mt1-pass.webp", "card": { "title": "", "org": "", "name": "", "lines": [""] }, "text": "짧은 글" },
            "form": { "title": "", "sub": "", "fields": [ { "label": "", "value": "이미 채워진 칸" }, { "label": "", "no": "1", "answer": "", "accept": [""], "exact": false }, { "label": "", "no": "4", "options": ["", ""], "answer": "" } ] }, "notes": [["1", "정보가 있는 곳"]] },
    "t2": { "lead": "", "instruction": ["", "", ""], "points": ["", "", "", ""], "model": { "text": "", "words": 36, "notes": "" } }
  },
  "index": { "hoeren": { "t1": "", "t2": "", "t3": "" }, "lesen": {…}, "schreiben": ["", ""], "sprechen": { "t2": "", "t3": "" }, "short": "목록에 나오는 한 줄" },
  "skript": { "t1": { "0": "예시 대본", "1": "" }, "t2": { "0": "", "6": "" }, "t3": [["이름", "대사"]] }
}
```

- `accept`: 맞는 것으로 볼 답을 모두 적습니다. 대소문자, 앞뒤 공백, 문장 부호는 화면이 알아서 맞춥니다. `exact: true`(숫자, 날짜, 이름)이면 목록에 있는 답만 맞고, `false`이면 철자가 조금 틀려도 맞는 것으로 봅니다.
- `t3.example`에 쓴 보기와 광고는 문항의 정답이 될 수 없습니다. Hören Teil 3의 남는 보기는 세 개, Lesen Teil 3의 남는 광고도 세 개이고 `x`는 한 번 나옵니다.
- `docs.photo`는 신분증의 사진입니다. 카드에 사진이 하나 더 있으면 `photo2`에 적습니다(5회의 개 사진).
- `index`, `skript`, `schreiben.t1.notes`는 시험 화면에 넣지 않습니다. `skript`는 해설 페이지가 씁니다.
