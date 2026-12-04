"""Fetch cement dispatches (company + industry, domestic/export/total) and 50kg bag price (SPI) monthly from Ask Analyst data bank.
Output: state/intel_cement_aa.json  {series:{key:{label,unit,source,obs:{YYYY-MM:value}}}, fetched}"""
import requests, json, re, time, datetime, os
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36",
     "Origin": "https://www.askanalyst.com.pk", "Referer": "https://www.askanalyst.com.pk/"}
A = "https://api.askanalyst.com.pk/api"
L = requests.get(A + "/searchlist", headers=H, timeout=60).json()
EXTRA = {"122_SPI_Cement", "429_CPI_WPI", "431_CPI_WPI", "360_CPI_WPI", "426_CPI_WPI", "420_CPI_WPI", "463_ENERGY_OGRA", "466_ENERGY_OGRA", "461_ENERGY_OPEC", "460_ENERGY_OPEC"}
want = [x for x in L if x.get("value") and (x["value"].startswith("Cement_Dispatches_") or x["value"].strip() in EXTRA)]
out = {"series": {}, "fetched": datetime.datetime.utcnow().isoformat() + "Z",
       "source": "Ask Analyst Data Bank (api.askanalyst.com.pk/api/inflation), monthly; underlying: APCMA / PBS"}
fails = []
for x in want:
    v = x["value"].strip(); cls = v.split("_")[1]
    body = {"data": [x], "classification": cls, "frequency": "Month", "timePeriod": ["2018-01-01", datetime.date.today().isoformat()], "selectedMonth": "Jun"}
    ok = False
    for t in range(3):
        try:
            r = requests.post(A + "/inflation", json=body, headers=H, timeout=90)
            if r.ok and r.text.startswith("{"):
                d = r.json(); obs = {}
                for row in d["table"]:
                    if row["data"]:
                        try: val = float(str(row["data"][0]["value"]).replace(",", ""))
                        except Exception: continue
                        obs[row["date2"][:7]] = val
                out["series"][v] = {"label": x["label"].strip(), "obs": obs}; ok = True; break
        except Exception as e:
            err = str(e)
        time.sleep(3)
    if not ok: fails.append(v)
    time.sleep(0.7)
out["fails"] = fails
json.dump(out, open("state/intel_cement_aa.json", "w"))
for k, s in list(out["series"].items())[:3] + [(k, s) for k, s in out["series"].items() if "SPI" in k or k.endswith("_0")]:
    o = s["obs"]; ks = sorted(o); print(k, s["label"], len(o), ks[:1], ks[-3:], [o[i] for i in ks[-3:]])
print("fails", fails, "n", len(out["series"]))
