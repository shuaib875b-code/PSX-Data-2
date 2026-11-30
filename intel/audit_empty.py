import sys, csv, os
sys.path.insert(0, "intel")
import fetch_reports_pilot as f
out = []
for x in csv.DictReader(open("intel/audit_urls.csv")):
    try:
        r = f.dl(x["url"]); b = r.content
        out.append({"symbol": x["symbol"], "report_id": x["report_id"], "status": r.status_code, "ctype": r.headers.get("content-type", ""), "disp": r.headers.get("content-disposition", "")[:80], "size": len(b), "magic": b[:8].hex(), "head": b[:120].decode("latin1").replace("\n", " ").replace(",", ";")})
    except Exception as e: out.append({"symbol": x["symbol"], "report_id": x["report_id"], "status": "err", "ctype": str(e)[:80], "disp": "", "size": 0, "magic": "", "head": ""})
os.makedirs("state/intel_audit", exist_ok=True)
w = csv.DictWriter(open("state/intel_audit/empty.csv", "w", newline=""), list(out[0])); w.writeheader(); w.writerows(out)
