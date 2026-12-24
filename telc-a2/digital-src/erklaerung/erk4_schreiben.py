# telc A2 Modelltest 4 — 해설 데이터 (Schreiben, Sprechen)

FORMULAR = {
  "title": "우편물 전송 신청",
  "situation": "직장 동료 Omid Hashemi가 이사합니다. 이사한 뒤에도 편지를 받을 수 있도록 우체국에 우편물 전송(Nachsendeauftrag)을 신청합니다. 신분증, 임대차 계약서, 짧은 글에서 빠진 정보 다섯 가지를 찾아 신청서에 씁니다.",
  "tip": "신청서에는 옛 주소와 새 주소를 쓰는 칸이 따로 있습니다. 옛 주소는 신분증에, 새 주소는 임대차 계약서에 있습니다. 거리 이름과 번지, 우편번호와 도시를 나누어 쓰는 칸도 확인하십시오.",
  "text_ko": "Hashemi 씨는 몇 년 전부터 더 큰 집을 구하고 있었는데, 드디어 Verden에서 찾았습니다. 아내와 두 아이도 물론 함께 갑니다. 중요한 편지를 잃어버리지 않도록, 우체국이 1년 동안 모든 우편물을 새 주소로 보내 주기를 바랍니다.",
  "items": [
    {"no": "1", "ans": "Pappelallee 3", "label_ko": "새 거리 이름과 번지",
     "basis": [["Pappelallee 3, 27283 Verden", "임대차 계약서에 적힌 새집 주소"]],
     "why": "임대차 계약서(Mietvertrag)에 새집 주소가 있습니다. 이 칸에는 거리 이름과 번지만 씁니다.",
     "trap": "신분증의 Ulmenweg 19는 옛 주소이고 신청서에 이미 적혀 있습니다."},
    {"no": "2", "ans": "27283 Verden", "label_ko": "새 우편번호와 도시",
     "basis": [["Pappelallee 3, 27283 Verden", "임대차 계약서에 적힌 새집 주소"]],
     "why": "같은 주소에서 우편번호와 도시 이름만 나누어 씁니다.",
     "trap": ""},
    {"no": "3", "ans": "1. August 2027", "label_ko": "신청이 시작되는 날",
     "basis": [["Mietbeginn: 1. August 2027", "임대 시작: 2027년 8월 1일"]],
     "why": "gültig ab은 ‘…부터 유효한’입니다. 새집에 들어가는 날부터 편지를 새 주소로 받아야 하므로 임대가 시작되는 날을 씁니다.",
     "trap": "신분증에 있는 날짜는 생년월일입니다."},
    {"no": "4", "ans": "12 Monate", "label_ko": "기간",
     "basis": [["soll die Post ein ganzes Jahr lang alles an die neue Adresse schicken", "우체국이 1년 동안 모든 우편물을 새 주소로 보내 주기를 바랍니다"]],
     "why": "ein ganzes Jahr(꼬박 1년)는 12개월입니다. 신청서에는 기간이 달로 적혀 있습니다.",
     "trap": ""},
    {"no": "5", "ans": "die ganze Familie", "label_ko": "신청 대상",
     "basis": [["Seine Frau und die beiden Kinder kommen natürlich mit.", "아내와 두 아이도 물론 함께 갑니다."]],
     "why": "아내와 두 아이도 함께 이사하므로 가족 모두의 편지를 새 주소로 받아야 합니다.",
     "trap": "신청서에 Hashemi 씨의 이름만 있어서 nur eine Person을 고르기 쉽습니다."},
  ],
  "vocab": [["der Nachsendeauftrag, ¨-e", "우편물 전송 신청"], ["der Mietvertrag, ¨-e", "임대차 계약서"], ["umziehen", "이사하다"], ["gültig", "유효한"], ["die Dauer", "기간"]]}

EMAIL = {
  "title": "Wübben 씨에게 보내는 이메일",
  "situation": "Dessau로 가는 기차에서 옆자리에 앉았던 Wübben 씨의 가방을 잘못 가져왔습니다. 가방 안에 있던 이메일 주소로 편지를 씁니다. 잘 모르는 사람이므로 Sie를 씁니다.",
  "points": [
    ["Entschuldigung", "사과", "Leider habe ich gestern im Zug Ihre Tasche mitgenommen. Das tut mir sehr leid!"],
    ["Ihre eigene Tasche", "내 가방", "Meine Tasche ist auch schwarz, aber sie hat einen roten Griff."],
    ["Treffpunkt", "만날 곳", "Können wir uns morgen um sechs Uhr am Hauptbahnhof treffen?"],
    ["Telefonnummer", "전화번호", "Sie können mich auch anrufen. Meine Nummer ist 0171 / 392 00 71."]],
  "traps": [
    "Ihre Tasche(당신의 가방)는 대문자로, ihre Tasche(그 여자의 가방)는 소문자로 씁니다. Wübben 씨에게 쓰는 편지이므로 Ihre입니다.",
    "만날 곳에는 장소만 쓰지 말고 시각도 함께 씁니다: morgen um sechs Uhr am Hauptbahnhof.",
    "사과할 때는 무엇이 미안한지 먼저 씁니다. „Entschuldigung!“만으로는 무슨 일인지 알 수 없습니다.",
    "leider를 문장 맨 앞에 두면 동사가 바로 뒤에 옵니다: Leider habe ich …"],
  "structure": [["Anrede", "Sehr geehrte Frau Wübben,"], ["Einleitung", "leider habe ich gestern im Zug Ihre Tasche mitgenommen."], ["3 Punkte", "Entschuldigung · eigene Tasche · Treffpunkt"], ["Gruß", "Freundliche Grüße\nAyo Adebayo"]],
  "model_ko": ["Wübben 씨께",
    "제가 어제 기차에서 Wübben 씨의 가방을 잘못 가져왔습니다. 정말 죄송합니다! 제 가방도 검은색이지만 손잡이가 빨간색입니다. 내일 여섯 시에 중앙역에서 만날 수 있을까요? 안내 창구 앞에서 기다리겠습니다.",
    "Ayo Adebayo 드림"],
  "redemittel": [
    ["Leider habe ich … mitgenommen.", "제가 …를 잘못 가져왔습니다."],
    ["Das tut mir sehr leid.", "정말 죄송합니다."],
    ["Haben Sie vielleicht meine Tasche?", "혹시 제 가방을 가지고 계십니까?"],
    ["Können wir uns … treffen?", "…에서 만날 수 있을까요?"],
    ["Ich warte am …", "…에서 기다리겠습니다."],
    ["Sie erreichen mich unter der Nummer …", "…번으로 연락하시면 됩니다."]]}

SPRECHEN = {
  "t1": {
    "task": "카드의 단어(Name? · Alter? · Land? · Wohnort? · Sprachen? · Beruf? · Hobby?)를 보고 자기소개를 합니다. 그다음 시험관이 철자나 숫자를 묻고 질문을 하나 더 합니다. 예시에서는 사는 거리의 이름과 출근하는 방법을 묻습니다.",
    "points": [
      "거리 이름의 철자를 물을 수 있으므로 자기 집 주소를 독일어 알파벳으로 말하는 연습을 해 둡니다.",
      "W(베), V(파우), Y(윕실론), ß(에스체트)처럼 헷갈리는 글자를 따로 연습하십시오.",
      "Wie kommen Sie …?에는 교통수단과 걸리는 시간을 함께 말합니다: Mit dem Fahrrad. Es sind nur zehn Minuten."],
    "redemittel": [
      ["Ich wohne in der …straße 12.", "…길 12번지에 삽니다."],
      ["Seit drei Jahren lebe ich in …", "3년 전부터 …에 살고 있습니다."],
      ["Zurzeit mache ich eine Ausbildung zum/zur …", "지금 … 직업 교육을 받고 있습니다."],
      ["In meiner Freizeit nähe ich Kleider.", "여가 시간에는 옷을 만듭니다."],
      ["Ich fahre mit dem Bus zur Arbeit.", "버스를 타고 출근합니다."]]},
  "t2": {
    "task": "주제는 „Namen“(이름)입니다. 카드의 의문사로 짝에게 질문하고, 짝의 질문에 대답합니다. 카드는 Wer …?, Wie …?, Was …?, Wie oft …?, Warum …?, Welcher …?, Wo …?, 그리고 자유롭게 묻는 카드 …?입니다.",
    "points": [
      "Welcher …? 뒤에는 남성 명사가 옵니다: Welcher Name gefällt Ihnen besonders gut?",
      "한국 이름의 뜻을 짧게 준비해 두면 좋습니다: Mein Vorname bedeutet …",
      "Warum …?에는 weil이나 denn으로 대답합니다: Weil der Name kurz ist."],
    "redemittel": [
      ["Wer hat Ihren Namen ausgesucht?", "이름을 누가 지어 주셨습니까?"],
      ["Was bedeutet Ihr Vorname?", "이름은 무슨 뜻입니까?"],
      ["Wie schreibt man Ihren Familiennamen?", "성은 철자를 어떻게 씁니까?"],
      ["Welcher Name gefällt Ihnen?", "어떤 이름이 마음에 드십니까?"],
      ["Wie nennen Ihre Freunde Sie?", "친구들은 뭐라고 부릅니까?"]]},
  "t3": {
    "task": "둘이 함께 퀴즈에 응모해서 80유로를 탔습니다. 이 돈을 어떻게 쓸지 제안하고, 두 가지를 함께 정합니다.",
    "a": "Ausflug ans Meer(바다로 나들이) · ein Spiel kaufen(게임 사기) · Freunde einladen(친구들 초대하기) · spenden(기부하기)",
    "b": "essen gehen(외식하기) · Konzertkarten(음악회 표) · für den Urlaub sparen(휴가비로 모으기) · Geschenk für die Lehrerin(선생님 선물)",
    "points": [
      "80유로로 두 가지를 다 할 수 있는지 비용을 이야기합니다: Was kostet denn die Fahrt? – Ungefähr fünfundzwanzig Euro für jeden.",
      "제안을 거절하면 다른 제안을 바로 이어서 합니다: Lieber nicht … Wie findest du …?",
      "마지막에는 언제 할지도 정합니다: Das bringen wir ihr am letzten Kurstag mit."],
    "redemittel": [
      ["Was machen wir mit dem Geld?", "이 돈으로 뭐 할까요?"],
      ["Wie findest du einen Ausflug ans Meer?", "바다로 놀러 가는 건 어때요?"],
      ["Das ist mir zu teuer.", "그건 너무 비싼 것 같아요."],
      ["Dann haben wir noch … Euro übrig.", "그러면 …유로가 남아요."],
      ["Davon können wir … kaufen.", "그 돈으로 …를 살 수 있어요."],
      ["Einverstanden!", "좋아요!"]]}}
