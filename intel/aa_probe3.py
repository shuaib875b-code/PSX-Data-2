import requests, re, os
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
s = requests.get("https://www.askanalyst.com.pk/_next/static/chunks/1cupq9qdlcu94.js", headers=H, timeout=60).text
os.makedirs("state/intel_debug", exist_ok=True)
open("state/intel_debug/aa_databank_chunk.js", "w").write(s); print(len(s))
