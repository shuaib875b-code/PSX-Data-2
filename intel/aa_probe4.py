import requests, json, re, os
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
     "Origin": "https://www.askanalyst.com.pk", "Referer": "https://www.askanalyst.com.pk/"}
A = "https://api.askanalyst.com.pk/api"
os.makedirs("state/intel_debug", exist_ok=True)
r = requests.get(A + "/searchlist", headers=H, timeout=60)
print("searchlist", r.status_code, len(r.text), r.text[:300])
out = []
try:
    L = r.json()
except Exception:
    L = []
json.dump(L, open("state/intel_debug/aa_searchlist.json", "w"))
print("n", len(L))
kw = re.compile(r"cement|dispatch|bag|steel|scrap|coal|auto|car|vehicle|sale", re.I)
hit = [x for x in L if kw.search(json.dumps(x))]
print("hits", len(hit))
for x in hit[:80]: print(x)
# try fetching first cement-ish items
cem = [x for x in L if re.search("cement|bag", json.dumps(x), re.I)]
for freq in ("Month", "Quarter", "Day", "Year"):
    if not cem: break
    sel = cem[:2]
    cls = [x["value"].split("_")[1] for x in sel if "_" in x.get("value", "")]
    body = {"data": sel, "classification": cls[-1:] and cls[-1] or "", "frequency": freq, "timePeriod": ["2018-01-01", "2026-12-31"], "selectedMonth": "Jun"}
    rr = requests.post(A + "/inflation", json=body, headers=H, timeout=60)
    print("POST", freq, rr.status_code, rr.text[:600])
    if rr.ok:
        open(f"state/intel_debug/aa_cement_{freq}.json", "w").write(rr.text)
