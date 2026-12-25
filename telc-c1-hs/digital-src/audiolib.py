"""듣기 음원의 주소와 길이.

1–8회 음원(MP3)은 이 앱 폴더(telc-c1-hs/)에 있습니다. 9회부터는 SODA-TELC-AUDIO 저장소의 telc-c1-hs/ 폴더에 있습니다(GitHub Pages 1 GB 한도).
9회부터의 길이는 audio.json에 적어 둡니다. 음원 저장소를 이 저장소 옆(../../../soda-telc-audio)이나 환경 변수 SODA_TELC_AUDIO에 두고
빌드하면 ffprobe로 다시 재서 audio.json을 고칩니다.
"""
import json
import os
import subprocess
import sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = 9   # 이 회차부터 음원 저장소에 있습니다
URL = "https://sophiadeutschakademie.github.io/SODA-TELC-AUDIO/telc-c1-hs/"
JSON = os.path.join(HERE, "audio.json")


def name(n, k):
    return f"telc C1 HS Modelltest {n}.{k}.mp3"


def src(n, k):
    return (URL if n >= FIRST else "") + quote(name(n, k))


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return round(float(out), 2)


def folder():
    cands = [os.environ.get("SODA_TELC_AUDIO", ""), os.path.join(HERE, "..", "..", "..", "soda-telc-audio")]
    for c in cands:
        p = os.path.join(c, "telc-c1-hs") if c else ""
        if p and os.path.isdir(p):
            return p
    return ""


def durations(n, repo):
    """Teil 1–3의 길이(초). repo: 이 앱 폴더"""
    if n < FIRST:
        paths = [os.path.join(repo, name(n, k)) for k in (1, 2, 3)]
        for p in paths:
            if not os.path.exists(p):
                sys.exit(f"Audio fehlt: {p}")
        return [probe(p) for p in paths]
    known = json.load(open(JSON, encoding="utf-8")) if os.path.exists(JSON) else {}
    d = folder()
    if d and all(os.path.exists(os.path.join(d, name(n, k))) for k in (1, 2, 3)):
        val = [probe(os.path.join(d, name(n, k))) for k in (1, 2, 3)]
        if known.get(str(n)) != val:
            known[str(n)] = val
            json.dump(dict(sorted(known.items(), key=lambda x: int(x[0]))), open(JSON, "w", encoding="utf-8"), indent=1)
    if str(n) not in known:
        sys.exit(f"음원 길이를 알 수 없습니다: Modelltest {n} (audio.json에 없고 음원 저장소도 찾지 못함)")
    return known[str(n)]
