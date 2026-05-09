import re
from pathlib import Path
import esprima
html = Path("timetable-new.htm").read_text(encoding="utf-8")
scripts = re.findall(r"<script[^>]*>(.*?)</script>", html, flags=re.S|re.I)
print("found", len(scripts), "script blocks")
for i,s in enumerate(scripts):
    code = s.strip()
    if not code:
        print(f"block {i}: empty")
        continue
    try:
        esprima.parseScript(code)
        print(f"block {i}: OK")
    except Exception as e:
        print(f"block {i}: ERROR {e}")
        print(code[:400])
