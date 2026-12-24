# telc A2 Modelltest 1 — 해설 데이터 (Schreiben, Sprechen)

FORMULAR = {
  "title": "버스 정기권 신청",
  "situation": "친구 Bohdan Lysenko가 버스로 출퇴근하려고 월 정기권을 신청합니다. 신분증, 사원증, 짧은 글에서 빠진 정보 다섯 가지를 찾아 신청서에 씁니다.",
  "tip": "빈칸의 항목 이름부터 읽고, 그 정보를 신분증이나 카드에서 찾을지 글에서 찾을지 정하십시오. 문장으로 쓸 필요는 없습니다. 단어나 숫자만 정확히 옮겨 쓰면 됩니다. 표시하는 칸은 글의 표현을 다른 말로 바꿔 놓았으므로 뜻을 비교해야 합니다.",
  "text_ko": "Lysenko 씨는 3월부터 새 직장에 다닙니다. 아침에 Fasanenweg 정류장에서 버스를 타고 Nordpark까지 갑니다. 그래서 4월부터 월 정기권이 필요하고, 정기권은 우편으로 받고 싶어 합니다. 돈은 매달 자기 계좌에서 빠져나가게 하려고 합니다.",
  "items": [
    {"no": "1", "ans": "Elektro Immel (GmbH)", "label_ko": "고용주 이름",
     "basis": [["Elektro Immel GmbH", "사원증에 적힌 회사 이름"]],
     "why": "Arbeitgeber는 직원을 고용한 회사나 사람입니다. 회사 이름은 글에 없고 사원증(Mitarbeiterausweis)에만 있습니다. GmbH는 쓰지 않아도 됩니다.",
     "trap": ""},
    {"no": "2", "ans": "Nordpark", "label_ko": "내리는 곳(정류장)",
     "basis": [["Morgens steigt er an der Haltestelle Fasanenweg ein und fährt bis zum Nordpark.", "아침에 Fasanenweg 정류장에서 타서 Nordpark까지 갑니다."]],
     "why": "einsteigen은 ‘타다’, aussteigen은 ‘내리다’입니다. bis zum Nordpark(Nordpark까지) 가므로 거기에서 내립니다.",
     "trap": "Fasanenweg는 타는 곳(Einstieg)이고 신청서에 이미 적혀 있습니다."},
    {"no": "3", "ans": "(1.) April", "label_ko": "정기권을 쓰기 시작하는 때",
     "basis": [["Ab April braucht er deshalb eine Monatskarte", "그래서 4월부터 월 정기권이 필요합니다"]],
     "why": "gültig ab은 ‘…부터 쓸 수 있는’이라는 뜻입니다. ab April이므로 April이나 1. April이라고 씁니다.",
     "trap": "März(3월)는 새 직장에 다니기 시작한 달입니다."},
    {"no": "4", "ans": "vom Konto", "label_ko": "돈을 내는 방법",
     "basis": [["Das Geld soll jeden Monat von seinem Konto abgebucht werden.", "돈은 매달 계좌에서 빠져나가게 하려고 합니다."]],
     "why": "abbuchen은 ‘계좌에서 돈을 빼 가다’입니다. 그래서 vom Konto에 표시합니다.",
     "trap": ""},
    {"no": "5", "ans": "per Post", "label_ko": "정기권을 받는 방법",
     "basis": [["die er zugeschickt bekommen möchte", "우편으로 받고 싶어 하는 (정기권)"]],
     "why": "zuschicken은 ‘우편으로 보내다’이고 zugeschickt bekommen은 ‘우편으로 받다’입니다.",
     "trap": "am Schalter는 창구에 직접 가서 받는 것입니다."},
  ],
  "vocab": [["die Monatskarte, -n", "월 정기권"], ["die Haltestelle, -n", "정류장"], ["der Arbeitgeber, -", "고용주"], ["gültig", "유효한"], ["der Schalter, -", "창구"]]}

EMAIL = {
  "title": "Nikos에게 보내는 이메일",
  "situation": "친구 Nikos가 금요일 15시에 도착하는데 나는 19시까지 일해야 합니다. 내가 집에 없는 동안 어떻게 하면 되는지 알려 줍니다. 친구에게 쓰므로 du를 쓰고, „Lieber Nikos,“로 시작해 „Liebe Grüße“와 이름으로 끝냅니다.",
  "points": [
    ["Weg vom Bahnhof zur Wohnung", "역에서 집까지 오는 길", "Vom Bahnhof nimmst du am besten den Bus 4 bis zum Stadtpark."],
    ["Wohnungsschlüssel", "집 열쇠", "Den Schlüssel bekommst du bei meiner Nachbarin, Frau Fromm."],
    ["etwas zu essen", "먹을 것", "Im Kühlschrank steht eine Suppe für dich."],
    ["gemeinsamer Abend", "함께 보낼 저녁", "Ab halb acht bin ich zu Hause, dann kochen wir zusammen."]],
  "traps": [
    "오는 길을 고르고 „Du kannst mit dem Bus fahren.“이라고만 쓰면 정보가 모자랍니다. 몇 번 버스를 타고 어디에서 내리는지 씁니다.",
    "Nikos는 친구이므로 Sie를 쓰지 않습니다. du, dich, dir, dein으로 맞춥니다.",
    "네 항목을 모두 짧게 쓰는 것보다 세 항목을 한두 문장씩 쓰는 편이 좋습니다. 점수는 세 항목에만 줍니다.",
    "인사와 이름을 빠뜨리면 형식 점수를 잃습니다."],
  "structure": [["Anrede", "Lieber Nikos,"], ["Einleitung", "am Freitag muss ich leider bis sieben Uhr arbeiten."], ["3 Punkte", "Bus · Schlüssel · Essen (je 1–2 Sätze)"], ["Schluss", "Ich freue mich auf dich!"], ["Gruß", "Liebe Grüße\nThandi"]],
  "model_ko": ["Nikos에게,",
    "아쉽게도 금요일에는 일곱 시까지 일해야 해요. 역에서는 4번 버스를 타고 Stadtpark까지 오는 게 제일 좋아요. 열쇠는 제 이웃 Fromm 씨에게 받으면 돼요. 냉장고에 수프를 넣어 두었어요.",
    "얼른 만나고 싶어요!\n안부를 전하며\nThandi"],
  "redemittel": [
    ["Ich muss leider bis … Uhr arbeiten.", "아쉽게도 … 시까지 일해야 해요."],
    ["Nimm am besten den Bus …", "… 번 버스를 타는 게 제일 좋아요."],
    ["Steig an der Haltestelle … aus.", "… 정류장에서 내리면 돼요."],
    ["Den Schlüssel bekommst du bei …", "열쇠는 …에게 받으면 돼요."],
    ["Im Kühlschrank steht/liegt …", "냉장고에 …가 있어요."],
    ["Ab … Uhr bin ich zu Hause.", "… 시부터는 집에 있어요."]]}

SPRECHEN = {
  "t1": {
    "task": "카드의 단어(Name? · Alter? · Land? · Wohnort? · Sprachen? · Beruf? · Hobby?)를 보고 자기소개를 합니다. 그다음 시험관이 이름의 철자나 숫자를 묻고 질문을 하나 더 합니다.",
    "points": [
      "단어만 말하지 말고 완전한 문장으로 말합니다. 단어 하나에 한 문장이면 충분합니다.",
      "이름의 철자는 독일어 알파벳으로 천천히 말합니다. 전화번호나 우편번호처럼 숫자를 물을 때도 있으니 미리 연습해 두십시오.",
      "문장을 모두 ich로 시작하지 않아도 됩니다. 예시처럼 „Seit zwei Jahren wohne ich in Worms.“라고 하면 더 자연스럽습니다."],
    "redemittel": [
      ["Ich heiße … / Mein Name ist …", "제 이름은 …입니다."],
      ["Ich bin … Jahre alt und komme aus Korea.", "저는 …살이고 한국에서 왔습니다."],
      ["Seit … wohne ich in …", "…부터 …에 살고 있습니다."],
      ["Ich spreche Koreanisch, Englisch und ein bisschen Deutsch.", "한국어와 영어를 하고, 독일어도 조금 합니다."],
      ["In meiner Freizeit … ich gern.", "여가 시간에는 …를 즐겨 합니다."]]},
  "t2": {
    "task": "주제는 „Als Kind“(어렸을 때)입니다. 카드의 의문사로 짝에게 질문하고, 짝의 질문에 대답합니다. 카드는 Was …?, Wo …?, Wann …?, Wohin …?, Wer …?, Wie oft …?, Wie lange …?, 그리고 자유롭게 묻는 카드 …?입니다.",
    "points": [
      "어렸을 때를 묻는 질문이므로 과거로 말합니다. haben, sein, 화법조동사는 Präteritum(hatte, war, durfte, musste)으로, 다른 동사는 Perfekt로 말하면 됩니다.",
      "의문사 뒤에 바로 동사가 옵니다: Wo haben Sie als Kind gespielt?",
      "대답에는 정보를 하나 더 붙입니다: Nur eine halbe Stunde. Danach musste ich ins Bett."],
    "redemittel": [
      ["Was haben Sie als Kind gern gegessen?", "어렸을 때 무엇을 즐겨 드셨습니까?"],
      ["Wo haben Sie als Kind gespielt?", "어렸을 때 어디에서 놀았습니까?"],
      ["Wohin sind Sie in den Ferien gefahren?", "방학에 어디로 갔습니까?"],
      ["Wie lange durften Sie abends fernsehen?", "저녁에 텔레비전을 얼마나 볼 수 있었습니까?"],
      ["Hatten Sie ein Haustier?", "반려동물이 있었습니까?"]]},
  "t3": {
    "task": "토요일에 둘이 호수로 수영하러 가려고 했는데 하루 종일 비가 온다고 합니다. 대신 무엇을 할지 제안하고, 두 가지를 함께 정합니다.",
    "a": "Museum(박물관) · Pizza backen(피자 굽기) · Hallenbad(실내 수영장) · Karten spielen(카드놀이)",
    "b": "Kino(영화관) · Fotos sortieren(사진 정리) · Bowling(볼링) · Flohmarkt in der Halle(실내 벼룩시장)",
    "points": [
      "자기 카드에 있는 것을 제안합니다. 한꺼번에 다 말하지 말고 하나씩 제안하고 짝의 의견을 듣습니다.",
      "거절할 때는 이유를 붙이고 다른 제안을 합니다: Lieber nicht, im Museum war ich erst letzte Woche. Wie wäre es mit Bowling?",
      "마지막에 두 가지를 정하고 언제, 어디에서 만날지도 말합니다."],
    "redemittel": [
      ["Wollen wir ins Kino gehen?", "영화 보러 갈까요?"],
      ["Wie wäre es mit …?", "…는 어때요?"],
      ["Lieber nicht, denn …", "그건 좀 그래요. …거든요."],
      ["Das ist mir zu teuer.", "그건 너무 비싼 것 같아요."],
      ["Gute Idee! Das machen wir.", "좋은 생각이에요! 그렇게 해요."],
      ["Dann treffen wir uns um … vor …", "그럼 … 시에 … 앞에서 만나요."]]}}
