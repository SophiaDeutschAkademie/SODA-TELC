# telc A2 Modelltest 3 — 해설 데이터 (Schreiben, Sprechen)

FORMULAR = {
  "title": "자전거 등록증 신청",
  "situation": "이웃인 Zahra Rezaei가 새 자전거를 사고 경찰서에 자전거 등록증(Fahrradpass)을 신청합니다. 신분증, 계산서, 짧은 글에서 빠진 정보 다섯 가지를 찾아 신청서에 씁니다.",
  "tip": "글에는 옛날 자전거와 새 자전거 이야기가 함께 나옵니다. 신청서는 새 자전거에 대한 것이므로 das neue(새것)로 시작하는 문장에서 정보를 찾으십시오. 날짜와 이름은 계산서에 있습니다.",
  "text_ko": "Rezaei 씨는 날마다 자전거를 타고 병원으로 출근합니다. 옛날 자전거는 파란색이었고 언제나 집 문 앞에 세워 두었는데, 2월에 누가 훔쳐 갔습니다. 새 자전거는 짙은 녹색이고 전기 모터가 달려 있으며, 밤에는 언제나 잠가 둔 지하 자전거 보관실에 있습니다.",
  "items": [
    {"no": "1", "ans": "Windspiel", "label_ko": "자전거 상표",
     "basis": [["Damenrad, Marke Windspiel", "여성용 자전거, 상표 Windspiel"]],
     "why": "die Marke는 ‘상표’입니다. 계산서에 상표 이름이 있습니다.",
     "trap": "계산서 맨 위에 있는 이름(Zweirad Kniep)은 자전거를 산 가게의 이름입니다. 상표가 아닙니다."},
    {"no": "2", "ans": "02.04.2027 (2. April 2027)", "label_ko": "산 날짜",
     "basis": [["Kaufdatum: 02.04.2027", "산 날짜: 2027년 4월 2일"]],
     "why": "신청서의 Gekauft am(산 날)은 계산서의 Kaufdatum과 같은 뜻입니다.",
     "trap": "글에 나오는 2월(Februar)은 옛날 자전거를 도둑맞은 때입니다."},
    {"no": "3", "ans": "dunkelgrün", "label_ko": "색",
     "basis": [["Das neue ist dunkelgrün", "새 자전거는 짙은 녹색입니다"]],
     "why": "das neue는 새 자전거(das neue Fahrrad)입니다. 색은 dunkelgrün이라고 붙여 씁니다.",
     "trap": "blau(파란색)는 옛날 자전거의 색입니다."},
    {"no": "4", "ans": "Elektrofahrrad", "label_ko": "자전거 종류",
     "basis": [["hat einen Elektromotor", "전기 모터가 달려 있습니다"]],
     "why": "전기 모터가 달린 자전거이므로 Elektrofahrrad(전기 자전거)에 표시합니다.",
     "trap": ""},
    {"no": "5", "ans": "im Haus", "label_ko": "밤에 자전거를 두는 곳",
     "basis": [["steht nachts immer im abgeschlossenen Fahrradkeller", "밤에는 언제나 잠가 둔 지하 자전거 보관실에 있습니다"]],
     "why": "der Keller(지하실)는 집 안에 있으므로 im Haus에 표시합니다.",
     "trap": "집 문 앞(vor der Haustür)은 옛날 자전거를 두던 곳입니다. 차고(Garage) 이야기는 없습니다."},
  ],
  "vocab": [["der Antrag, ¨-e", "신청(서)"], ["die Rechnung, -en", "계산서"], ["die Rahmennummer, -n", "차대 번호"], ["stehlen", "훔치다"], ["abgeschlossen", "잠긴"]]}

EMAIL = {
  "title": "Boran에게 보내는 이메일",
  "situation": "새 세탁기가 생겼는데 옛날 세탁기도 아직 잘 돌아갑니다. 처음으로 혼자 살게 된 친구 Boran에게 그 세탁기를 주려고 이메일을 씁니다. 친구이므로 du를 씁니다.",
  "points": [
    ["Alter und Größe", "세탁기가 몇 년 되었는지, 얼마나 큰지", "Sie ist fünf Jahre alt und nur 45 Zentimeter breit."],
    ["Preis", "가격", "Ich möchte sie dir schenken. Du musst also nichts bezahlen."],
    ["Abholung", "가지러 오기", "Kannst du sie am Samstag um elf Uhr abholen?"],
    ["Hilfe beim Tragen", "나르는 것을 도와줄 사람", "Bring bitte einen starken Freund mit, denn ich wohne im dritten Stock."]],
  "traps": [
    "세탁기는 여성 명사이므로 대명사는 sie입니다: Kannst du sie abholen? es라고 쓰지 마십시오.",
    "가격을 쓸 때는 돈을 받는지 그냥 주는지 분명하게 씁니다: Sie kostet 50 Euro. / Ich möchte sie dir schenken.",
    "abholen에는 요일이나 시각을 붙입니다. 언제 오라는 말이 없으면 정보가 모자랍니다.",
    "첫 문장에 왜 이메일을 쓰는지 밝히면 읽는 사람이 바로 이해합니다: Ich habe eine neue Waschmaschine."],
  "structure": [["Anrede", "Lieber Boran,"], ["Einleitung", "ich habe eine neue Waschmaschine …"], ["3 Punkte", "Preis · Abholung · Hilfe beim Tragen"], ["Gruß", "Viele Grüße\nMeera"]],
  "model_ko": ["Boran에게,",
    "세탁기가 새로 생겨서 전에 쓰던 세탁기를 그냥 주고 싶어요. 그러니까 돈은 안 내도 돼요. 토요일 열한 시에 가지러 올 수 있어요? 우리 집이 4층(독일식으로는 3층)이니까 힘센 친구를 한 명 데려오세요.",
    "안부를 전하며\nMeera"],
  "redemittel": [
    ["Ich möchte dir … schenken.", "…를 선물하고 싶어요."],
    ["Sie ist … Jahre alt, funktioniert aber noch gut.", "산 지 …년 됐지만 아직 잘 돌아가요."],
    ["Du musst nichts bezahlen.", "돈은 안 내도 돼요."],
    ["Kannst du sie am … um … Uhr abholen?", "…요일 …시에 가지러 올 수 있어요?"],
    ["Bring bitte … mit.", "…를 데려오세요. / 가져오세요."],
    ["Ich kann dir beim Tragen helfen.", "나르는 걸 도와줄 수 있어요."]]}

SPRECHEN = {
  "t1": {
    "task": "카드의 단어(Name? · Alter? · Land? · Wohnort? · Sprachen? · Beruf? · Hobby?)를 보고 자기소개를 합니다. 그다음 시험관이 철자나 숫자를 묻고 질문을 하나 더 합니다. 예시에서는 이름의 철자와 함께 사는 사람을 묻습니다.",
    "points": [
      "성이 아니라 이름(Vorname)의 철자를 물을 수도 있습니다. 무엇을 묻는지 잘 들으십시오.",
      "언어를 말할 때는 얼마나 잘하는지도 덧붙일 수 있습니다: Ich spreche ziemlich gut Deutsch.",
      "Mit wem …?(누구와 …?)으로 시작하는 질문에는 Mit …으로 대답합니다: Mit meiner Frau und unserem Sohn."],
    "redemittel": [
      ["Ich bin … und komme aus …", "저는 …이고 …에서 왔습니다."],
      ["Ich spreche … und ein bisschen …", "…를 하고 …도 조금 합니다."],
      ["Ich arbeite als …", "…로 일합니다."],
      ["Ich wohne mit meiner Familie zusammen.", "가족과 함께 삽니다."],
      ["Am Wochenende … ich gern …", "주말에는 …를 즐겨 합니다."]]},
  "t2": {
    "task": "주제는 „Schuhe“(신발)입니다. 카드의 의문사로 짝에게 질문하고, 짝의 질문에 대답합니다. 카드는 Was …?, Wo …?, Wann …?, Wie viele …?, Welche …?, Wie oft …?, Wer …?, 그리고 자유롭게 묻는 카드 …?입니다.",
    "points": [
      "신발은 켤레로 셉니다: Wie viele Paar Schuhe haben Sie? Paar 뒤에 복수 Schuhe가 옵니다.",
      "Welche …? 카드에는 색이나 종류를 물으면 됩니다: Welche Schuhe tragen Sie im Winter?",
      "대답에는 이유나 예를 붙입니다: Im Oktober. Für den Winter brauchte ich warme Stiefel."],
    "redemittel": [
      ["Wie viele Paar Schuhe haben Sie?", "신발이 몇 켤레 있으십니까?"],
      ["Wo kaufen Sie am liebsten Schuhe?", "신발을 어디에서 즐겨 사십니까?"],
      ["Welche Schuhe tragen Sie im Sommer?", "여름에는 어떤 신발을 신으십니까?"],
      ["Wann haben Sie zuletzt Schuhe gekauft?", "마지막으로 신발을 산 것이 언제입니까?"],
      ["Wie oft putzen Sie Ihre Schuhe?", "신발을 얼마나 자주 닦으십니까?"]]},
  "t3": {
    "task": "저녁에 집에 함께 있는데 갑자기 건물 전체의 전기가 나갔습니다. 내일 아침까지 전기가 들어오지 않습니다. 저녁에 무엇을 할지 제안하고, 두 가지를 함께 정합니다.",
    "a": "Kerzen anmachen(초 켜기) · Eis aufessen(아이스크림 다 먹기) · ins Restaurant gehen(식당에 가기) · spazieren gehen(산책하기)",
    "b": "Geschichten erzählen(이야기 들려주기) · Musik machen(음악 연주하기) · Nachbarn einladen(이웃 초대하기) · früh schlafen(일찍 자기)",
    "points": [
      "전기가 없으면 할 수 없는 일(TV 보기, 요리하기)은 제안하지 않습니다.",
      "sonst(안 그러면)로 이유를 붙이면 제안이 더 분명해집니다: Wir essen das Eis auf, sonst wird es weich.",
      "예시처럼 짝의 형편을 생각하는 말도 좋습니다: Du hast doch eine Gitarre."],
    "redemittel": [
      ["Was machen wir jetzt?", "이제 뭐 할까요?"],
      ["Hast du Kerzen?", "초 있어요?"],
      ["Wie wäre es mit Musik?", "음악은 어때요?"],
      ["Lieber nicht, ich habe nur noch fünf Euro.", "안 하는 게 좋겠어요. 돈이 5유로밖에 없어요."],
      ["Gute Idee! Aber vorher …", "좋은 생각이에요! 그런데 그 전에 …"],
      ["Dann machen wir das so.", "그럼 그렇게 해요."]]}}
