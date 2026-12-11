"""PSX DPS announcement history by keyword (all years) for management evaluation.
POST https://dps.psx.com.pk/announcements  type=C symbol query count offset date_from date_to page=annc
Output state/intel_mgmt_annc.json {sym:{keyword:[{date,time,title,doc_id}]}}.  usage: fetch_mgmt_annc.py [SYM,SYM] (default: intel/symbols.txt)"""
import requests, re, json, sys, time, html, os
from concurrent.futures import ThreadPoolExecutor
H = {"User-Agent": "Mozilla/5.0", "X-Requested-With": "XMLHttpRequest", "Referer": "https://dps.psx.com.pk/announcements/companies"}
KW = ["Chief Executive", "Chairman", "Disclosure of Interest"]
S = requests.Session(); S.headers.update(H)
def rows(doc):
    out = []
    for tr in re.findall(r"<tr.*?</tr>", doc, re.S):
        td = re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
        if len(td) < 5: continue
        t = [html.unescape(re.sub(r"<[^>]+>", " ", x)).strip() for x in td]
        ids = re.findall(r"(?:id=|/download/|data-id=\"?)(\d{5,7})", tr)
        out.append({"date": t[0], "time": t[1], "title": re.sub(r"\s+", " ", t[4])[:200], "doc_id": ids[0] if ids else None, "raw_links": re.findall(r'href="([^"]+)"', tr)[:2]})
    return out
def get(sym, kw, cap=300):
    res = []; off = 0
    while off < cap:
        for t in range(4):
            try:
                r = S.post("https://dps.psx.com.pk/announcements", data={"type": "C", "symbol": sym, "query": kw, "count": 50, "offset": off, "date_from": "", "date_to": "", "page": "annc"}, timeout=40)
                if r.status_code == 200: break
                print('HTTP', r.status_code, r.text[:200].replace(chr(10),' '), flush=True)
            except Exception as e: print('ERR', e, flush=True)
            time.sleep(2 + t * 2)
        else: return res, "fail"
        rs = rows(r.text); res += rs
        m = re.search(r'data-total="(\d+)"', r.text); tot = int(m.group(1)) if m else len(rs)
        off += 50
        if off >= tot or not rs: break
    return res, "ok"
def one(sym):
    d = {}
    for kw in KW:
        d[kw], st = get(sym, kw)
        if st != "ok": d["_status"] = "partial"
    time.sleep(0.3); return sym, d
syms = sys.argv[1].split(",") if len(sys.argv) > 1 else open("intel/symbols.txt").read().split()
out = {}
if os.path.exists("state/intel_mgmt_annc.json") and len(sys.argv) == 1: out = json.load(open("state/intel_mgmt_annc.json"))
todo = [s for s in syms if s not in out or out[s].get("_status")]
with ThreadPoolExecutor(5) as ex:
    for i, (s, d) in enumerate(ex.map(one, todo)):
        out[s] = d
        if i % 20 == 0: print(i, s, {k: len(v) for k, v in d.items() if isinstance(v, list)}, flush=True)
os.makedirs("state", exist_ok=True); json.dump(out, open("state/intel_mgmt_annc.json", "w"))
print("done", len(out))
