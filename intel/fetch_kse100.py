"""KSE-100 end-of-day history from the PSX Data Portal; raw response saved with its hash."""
import requests, hashlib, json, datetime as dt, os
u = "https://dps.psx.com.pk/timeseries/eod/KSE100"
r = requests.get(u, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://dps.psx.com.pk/indices", "X-Requested-With": "XMLHttpRequest"}, timeout=60)
r.raise_for_status(); j = r.json(); assert j.get("data"), r.text[:300]
os.makedirs("state/intel_raw/index", exist_ok=True)
json.dump({"url": u, "fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "sha256": hashlib.sha256(r.content).hexdigest(), "body": r.text}, open("state/intel_raw/index/kse100_eod.json", "w"))
print(len(j["data"]), "rows", j["data"][0], j["data"][-1])
