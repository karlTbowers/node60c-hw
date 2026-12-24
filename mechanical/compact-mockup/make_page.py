"""build/mockup.json + page.html -> build/node60-compact-case.html, one self-contained page.    python3 make_page.py"""
import array, base64, json
from pathlib import Path
H = Path(__file__).resolve().parent
d = json.loads((H / "build/mockup.json").read_text())
for o in d["options"].values():
    for p in o["parts"]:
        p["p"] = base64.b64encode(array.array("h", [round(v * 100) for v in p["p"]])).decode()
        p["i"] = base64.b64encode(array.array("I", p["i"])).decode()
t = (H / "page.html").read_text().replace("/*DATA*/null", json.dumps(d, separators=(",", ":")))
(H / "build/node60-compact-case.html").write_text(t)
print(len(t) // 1024, "KB")
