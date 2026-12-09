# telc Deutsch C1 Hochschule 해설 — 모든 회차가 함께 쓰는 글 (시험 구성, 점수, 쓰기 채점 기준, 말하기 진행·요령·표현)
# 근거: 시험지 1쪽 Testformat, 16·19쪽 말하기 지시문, 20쪽 Punkte, 31–34쪽 Kommentar, ../guide-data.json, ../sprechen-data.json

PUNKTE = [
    ["Lesen", "90분(Sprachbausteine 포함)", "Teil 1 문장 넣기 1–6, Teil 2 단락 찾기 7–12, Teil 3 richtig·falsch·nicht im Text 13–23과 제목 고르기 24", "문항당 2점 · 48점"],
    ["Sprachbausteine", "(Lesen 90분 안에)", "빈칸 25–46, 보기 a–d", "문항당 1점 · 22점"],
    ["Hören", "약 40분, 모두 한 번만 듣기", "Teil 1 여덟 사람의 의견 47–54, Teil 2 라디오 방송 55–64, Teil 3 강연 메모 65–74(직접 쓰기)", "Teil 1 문항당 1점, Teil 2·3 문항당 2점 · 48점"],
    ["Schreiben", "70분", "두 주제 가운데 하나, 350단어 이상", "48점"],
    ["Sprechen", "약 16분(준비 20분 따로)", "Teil 1A 발표, 1B 요약과 질문, Teil 2 Zitat 토론", "48점"],
]
PUNKTE_NOTE = ("필기(Lesen·Sprachbausteine·Hören·Schreiben)는 166점 만점에 99점(60%) 이상, 말하기는 48점 만점에 29점 이상이면 합격입니다. 합계는 214점 만점에 128점 이상이어야 합니다(시험지 20쪽).")

# Sprachbausteine 문항의 ‘묻는 것’ (erkN_lesen.py의 topic은 이 가운데 하나, 정답표 아래 표의 순서)
SB_TOPICS = ("관계대명사", "접속사·연결어", "동사 형태", "대명사·대명사적 부사", "격과 어미", "비교", "전치사", "부사", "어휘·연어", "맞춤법")

SCHREIBEN_INTRO = ("두 주제 가운데 하나를 골라 70분 동안 350단어 이상의 글을 씁니다. 두 주제 모두 대학 생활과 관련된 상황 설명, 과제 문장, "
                   "생각할 거리가 되는 Zitat 두 개로 이루어져 있습니다. 채점관은 상황 설명과 과제 문장이 요구하는 것(장단점, 자기 의견, 경험, 결론)을 "
                   "모두 했는지, 두 Zitat를 글 안에서 다뤘는지 봅니다(시험지 32쪽 Kommentar).")
SCHREIBEN_CRITERIA = [
    ["I", "Aufgabengerechtheit (과제 충실도)", "두 Zitat를 모두 다뤘는지, 상황 설명과 과제 문장의 요구를 채웠는지, 350단어를 넘겼는지 봅니다."],
    ["II", "Kommunikative Gestaltung (의사소통 구성)", "문단 구분, 연결어로 이어지는 논리, 글의 종류와 독자에 맞는 문체를 봅니다."],
    ["III", "Repertoire (표현 폭)", "어휘와 문장 구조의 다양성을 봅니다. 명사문, 수동, 기능동사구, 접속법 1식 같은 학술 문체와 정확한 연어가 들어갑니다."],
    ["IV", "Korrektheit (정확성)", "문법, 철자, 구두점을 봅니다. 형용사 어미, 전치사, 부문장의 동사 위치, 쉼표가 대표적입니다."],
]
SCHREIBEN_NOTE = ("기준마다 A 12점, B 8점, C 4점, D 0점으로 모두 48점입니다. 350단어보다 짧으면 Aufgabengerechtheit이 내려가고, "
                  "두 주제 가운데 어느 것도 다루지 않은 글은 ‘Thema verfehlt’로 모든 기준이 D입니다.")
SCHREIBEN_TIPS = [
    "처음 5분은 두 주제의 상황 설명과 Zitat를 읽고 고르는 데 씁니다. 두 Zitat에 대해 ‘인정할 점과 한계’가 바로 떠오르는 주제를 고르십시오.",
    "개요를 10분 동안 짜고 40분 동안 쓰고, 마지막 15분은 고쳐 봅니다. 첫 번째로 내용(두 Zitat, 입장, 결론, 단어 수), 두 번째로 형식(동사 위치, 어미, 쉼표)을 봅니다.",
    "결론에는 새 논점을 넣지 않습니다. 새 근거가 떠오르면 본문 문단에 넣습니다.",
]

SPRECHEN = {
    "head": "약 16분, 두 사람(또는 세 사람)이 함께 · 준비 20분",
    "intro": ("준비 시간 20분 동안 감독 아래에서 Teil 1 과제지를 받아 두 주제 가운데 하나를 고르고 메모합니다(문장이 아니라 낱말로). "
              "시험은 짧은 인사 대화로 시작하는데, 이 부분은 점수에 들어가지 않습니다."),
    "ablauf": [
        ["Vorbereitung", "20분", "Teil 1 과제지의 두 주제 가운데 하나를 고르고 메모합니다. 도구는 쓸 수 없습니다."],
        ["Kennenlernen", "짧게", "시험관과 짧게 인사하고 이야기합니다. 점수에 들어가지 않습니다."],
        ["Teil 1A Präsentation", "약 3분", "고른 주제로 짧은 발표를 합니다. 듣는 사람은 시험관이 아니라 파트너입니다."],
        ["Teil 1B Zusammenfassung und Anschlussfragen", "약 2분", "파트너가 발표에서 특히 눈에 띈 점을 요약하고 질문을 하나 이상 합니다. 발표자가 답합니다. 그다음 역할을 바꿉니다. 시험관도 질문할 수 있습니다."],
        ["Teil 2 Diskussion", "약 6분", "시험관이 Zitat 세 개 가운데 하나를 내놓습니다. 먼저 그 말을 어떻게 이해하는지 짧게 밝히고, 이어서 파트너와 토론합니다."],
    ],
    "t1": {
        "task": ("대학 새내기를 위한 안내 행사에서 약 3분 동안 짧은 발표(Kurzreferat)를 한다는 설정입니다. 도입(예, 자기 경험)과 결론을 넣고, "
                 "주제를 분명하고 자세하게, 잘 짜인 순서로 말해야 합니다. 발표가 끝나면 파트너가 요약하고 질문합니다."),
        "points": [
            "처음에 주제를 말하고 순서를 알리십시오: „Mein Vortrag hat drei Teile: Zuerst …, dann …, und am Ende …“ 채점관은 이런 짜임 신호를 봅니다(시험지 33쪽).",
            "메모는 낱말로만 씁니다. 문장을 적어 두면 읽게 되고, 읽는 말투는 유창성과 표현 폭에서 손해를 봅니다.",
            "주제 문장의 물음(Was halten Sie davon? Begründen Sie Ihre Meinung. Gibt es Gegenargumente?)에 모두 답했는지 확인하십시오. 마지막 물음을 빠뜨리기 쉽습니다.",
            "근거마다 구체적인 예(나라, 전공, 숫자, 자기 경험)를 하나씩 붙이면 3분이 자연스럽게 찹니다.",
            "시험관이 아니라 파트너를 보고 말합니다. 끝에는 한 문장으로 결론을 말하고 질문을 기다립니다: „Vielen Dank fürs Zuhören – ich freue mich auf Ihre Fragen.“",
        ],
        "zus_points": [
            "Teil 1B는 발표를 되풀이하는 것이 아니라 특히 눈에 띈 점을 골라 요약하고, 진짜 질문을 하나 이상 하는 과제입니다(시험지 33쪽).",
            "파트너의 발표를 들으며 ‘입장 · 근거 1 · 근거 2 · 결론’ 네 칸으로 메모하면 그대로 요약이 됩니다.",
            "질문은 발표에서 들은 내용과 이어져야 합니다. 발표에서 덜 다룬 면이나 반대 입장을 묻는 질문이 좋습니다.",
        ],
        "redemittel": [
            ["Ich möchte heute über die Frage sprechen, ob …", "오늘은 …인지에 대해 말씀드리겠습니다."],
            ["Ich habe dieses Thema gewählt, weil …", "제가 이 주제를 고른 것은 … 때문입니다."],
            ["Mein Vortrag hat drei Teile: Zuerst …, dann …, und am Ende …", "제 발표는 세 부분입니다. 먼저 …, 그다음 …, 마지막으로 …"],
            ["Zunächst zu …", "먼저 …부터 말씀드리겠습니다."],
            ["Ein weiterer wichtiger Punkt ist …", "또 하나 중요한 점은 …입니다."],
            ["Dagegen spricht allerdings, dass …", "하지만 …라는 점은 반대 근거가 됩니다."],
            ["Mein Fazit lautet: …", "제 결론은 이렇습니다. …"],
            ["Vielen Dank fürs Zuhören – ich freue mich auf Ihre Fragen.", "들어 주셔서 감사합니다. 질문을 기다리겠습니다."],
        ],
        "zus_redemittel": [
            ["Du hast über … gesprochen und dabei …", "…에 대해 이야기했고, 그러면서 …했어요."],
            ["Besonders interessant fand ich den Punkt, dass …", "…라는 점이 특히 흥미로웠어요."],
            ["Dein Fazit war, dass …", "결론은 …라는 것이었어요."],
            ["Dazu habe ich eine Frage: …", "거기에 대해 질문이 하나 있어요. …"],
            ["Wie siehst du das, wenn …?", "…라면 어떻게 생각해요?"],
        ],
    },
    "t2": {
        "task": ("시험관이 Zitat 세 개 가운데 하나를 내놓습니다. 지시문은 네 가지를 요구합니다. 이 말을 어떻게 이해하는지, 어디까지 동의하거나 반대하는지, "
                 "그 근거와 예, 그리고 파트너의 논거에 대한 반응입니다. 연습할 때는 세 Zitat를 차례로 써 볼 수 있습니다."),
        "steps": [
            ["1", "Wie verstehen Sie diese Aussage?", "Zitat를 자기 말로 풀어 설명합니다. 첫 발언이 토론의 방향을 정합니다."],
            ["2", "Stimmen Sie zu oder lehnen Sie sie ab?", "어디까지 동의하고 어디서부터 반대하는지 밝힙니다. 전부 찬성이나 전부 반대보다 ‘부분 동의’가 토론을 이어 가기 쉽습니다."],
            ["3", "Gründe und Beispiele", "근거마다 예를 하나씩 붙입니다. 자기 전공, 경험, 사회의 예가 좋습니다."],
            ["4", "Auf den Partner eingehen", "파트너의 말을 먼저 받고(인정이나 반박), 내 논거를 말한 뒤, 되묻습니다."],
        ],
        "points": [
            "Teil 2에서는 상호작용이 점수가 됩니다. 받아 말하기, 반대하기, 되묻기, 정리하기가 모두 들어가야 합니다(시험지 33쪽).",
            "Zitat를 쓴 사람의 시대와 직업(과학자, 작가, 교육 개혁가 …)을 이해에 활용할 수 있습니다. 모범 토론도 그렇게 시작합니다.",
            "토론이 기대 수준에 못 미치면 시험관이 질문으로 끼어듭니다. 그 전에 두 사람이 서로 묻고 답하며 이어 가는 것이 좋습니다.",
            "마지막에 공통점과 차이를 한두 문장으로 정리하면 토론이 깔끔하게 끝납니다. 꼭 합의할 필요는 없습니다.",
        ],
        "redemittel": [
            ["Ich verstehe das Zitat so, dass …", "저는 이 말을 …라는 뜻으로 이해합니다."],
            ["Da stimme ich dir zu, was … angeht. Trotzdem …", "…에 관해서는 동의해요. 그래도 …"],
            ["Das ist ein berechtigter Einwand. Vielleicht meint er aber …", "그건 타당한 반론이에요. 하지만 이 말을 한 사람은 어쩌면 …라는 뜻으로 말했을 수도 있어요."],
            ["Da würde ich widersprechen: …", "그 점에는 동의할 수 없어요. …"],
            ["Wie meinst du das genau?", "그게 정확히 무슨 뜻이에요?"],
            ["Gut, darauf können wir uns wahrscheinlich einigen.", "좋아요, 그 점에는 아마 둘 다 동의할 수 있을 것 같아요."],
            ["Dann würde ich den Satz so umformulieren: …", "그럼 그 말을 이렇게 바꿔 보고 싶어요. …"],
        ],
    },
    "kriterien": [
        ["Inhalt · Teil 1A", "발표의 구성, 근거, 예, 자기 입장이 모두 있는지 봅니다.", "6 · 4 · 2 · 0"],
        ["Inhalt · Teil 1B", "요약이 정확하고 질문이 발표 내용과 이어지는지 봅니다.", "4 · 2 · 1 · 0"],
        ["Inhalt · Teil 2", "Zitat 해석, 입장, 파트너 발언에 대한 반응이 이어지는지 봅니다.", "6 · 4 · 2 · 0"],
        ["Sprache · Flüssigkeit", "막힘 없이 이어서 말하는지, 침묵과 채움말이 길지 않은지 봅니다.", "8 · 5 · 2 · 0"],
        ["Sprache · Repertoire", "어휘와 문장 구조가 다양한지, 학술적인 표현을 쓰는지 봅니다.", "8 · 5 · 2 · 0"],
        ["Sprache · Grammatische Richtigkeit", "오류가 얼마나 잦고 심한지 봅니다.", "8 · 5 · 2 · 0"],
        ["Sprache · Aussprache und Intonation", "이해를 방해하지 않는지, 억양이 자연스러운지 봅니다.", "8 · 5 · 2 · 0"],
    ],
    "kriterien_note": "내용 16점과 언어 32점을 더해 48점이고, 29점 이상이면 합격입니다. 언어 점수는 시험 전체를 보고 한 번 매깁니다(시험지 32–33쪽).",
}
