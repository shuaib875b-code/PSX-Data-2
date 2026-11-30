"""Classify downloaded documents: real statements, notice, website pointer, other. Shard i of n."""
import sys, csv, re, json
sys.path.insert(0, "intel")
import fetch_reports_pilot as f
i, n = int(sys.argv[1]), int(sys.argv[2])
rows = list(csv.DictReader(open("intel/audit_urls.csv")))[i::n]
KW = {"fin_position": r"statement of financ\w* position|balance sheet|statement of assets", "profit_loss": r"profit or loss|income statement|profit and loss|statement of comprehensive income", "cash_flow": r"cash flow",
      "website": r"company'?s? website|on (?:the )?company'?s? web|uploaded (?:on|to) (?:the )?(?:dps|psx|portal)|available on (?:the )?(?:website|web)", "newspaper": r"newspaper|advertisement|published in", "board": r"board meeting|meeting of the board|board of directors will|notice is hereby"}
out = []
for x in rows:
    try:
        r = f.dl(x["url"]); txt, pages, ocr, sp = f.to_text(r.content)
        low = re.sub(r"\s+", " ", txt).lower(); hit = {k: len(re.findall(p, low)) for k, p in KW.items()}
        head = re.sub(r"\s+", " ", txt)[:260]
        out.append({**{k: x[k] for k in ("symbol", "report_id", "kind", "period_end", "missing", "url")}, "pages": pages, "ocr": ocr, "chars": len(txt), **hit, "head": head, "err": ""})
    except Exception as e:
        out.append({**{k: x[k] for k in ("symbol", "report_id", "kind", "period_end", "missing", "url")}, "err": str(e)[:150]})
    print(x["symbol"], x["report_id"], flush=True)
import os; os.makedirs("state/intel_audit", exist_ok=True)
keys = ["symbol", "report_id", "kind", "period_end", "missing", "url", "pages", "ocr", "chars", "fin_position", "profit_loss", "cash_flow", "website", "newspaper", "board", "head", "err"]
w = csv.DictWriter(open(f"state/intel_audit/audit_{i}.csv", "w", newline=""), keys); w.writeheader(); [w.writerow(o) for o in out]
