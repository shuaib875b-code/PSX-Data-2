"""Probe Ask Analyst site for data bank / sector endpoints. Output: state/intel_debug/aa_probe.txt"""
import re, requests, json
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
out = []
def get(u, **k):
    try:
        r = requests.get(u, headers=H, timeout=40, **k); out.append(f"GET {u} {r.status_code} {len(r.text)}"); return r
    except Exception as e:
        out.append(f"GET {u} ERR {e}"); return None
seen_js = set(); pages = []
for base in ["https://www.askanalyst.com.pk", "https://askanalyst.com.pk"]:
    for p in ["/", "/market", "/sitemap", "/sitemap.xml", "/databank", "/data-bank", "/data_bank", "/sector", "/sectors", "/macro"]:
        r = get(base + p)
        if r is not None and r.ok:
            pages.append((base + p, r.text))
for u, t in pages:
    for m in re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', t) + re.findall(r'"(/_next/static/[^"]+\.js)"', t):
        seen_js.add(m if m.startswith("http") else "https://www.askanalyst.com.pk" + m)
    for m in re.findall(r'href="(/[^"#]{2,60})"', t):
        out.append(f"LINK {u} -> {m}")
out.append(f"JS files {len(seen_js)}")
kw = re.compile(r'(databank|data-bank|data_bank|cement|dispatch|bag.?price|sector[a-z]*|macro[a-z]*|api\.askanalyst\.com\.pk/api/[A-Za-z0-9_/\-]+|["\'`]/api/[A-Za-z0-9_/\-]+)', re.I)
found = {}
for js in sorted(seen_js)[:150]:
    r = get(js)
    if r is None or not r.ok: continue
    for m in set(kw.findall(r.text)):
        found.setdefault(m, set()).add(js.rsplit("/", 1)[-1])
for k in sorted(found, key=str.lower): out.append(f"KW {k} :: {sorted(found[k])[:3]}")
# endpoint guesses on API
API = "https://api.askanalyst.com.pk/api"
for ep in ["databank", "data-bank", "sectors", "sector", "cement", "macro", "indicators", "sectorlist", "databanklist"]:
    for meth in ("GET", "POST"):
        try:
            r = requests.request(meth, f"{API}/{ep}", headers={**H, "Origin": "https://www.askanalyst.com.pk", "Referer": "https://www.askanalyst.com.pk/"}, json={} if meth == "POST" else None, timeout=30)
            out.append(f"API {meth} {ep} {r.status_code} {r.text[:150]!r}")
        except Exception as e:
            out.append(f"API {meth} {ep} ERR {e}")
import os; os.makedirs("state/intel_debug", exist_ok=True)
open("state/intel_debug/aa_probe.txt", "w").write("\n".join(out))
print("\n".join(out[:80]))
