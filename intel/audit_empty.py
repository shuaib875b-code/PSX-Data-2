import sys, csv, os, subprocess, tempfile
sys.path.insert(0, "intel")
import fetch_reports_pilot as f
out = []
for x in csv.DictReader(open("intel/audit_urls.csv")):
    r = f.dl(x["url"]); b = r.content
    if b[:4] != b"%PDF": out.append({"symbol": x["symbol"], "report_id": x["report_id"], "size": len(b), "pdfinfo": "not a pdf (status %s)" % r.status_code, "qpdf": "", "gs_pages": ""}); continue
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.pdf"); open(p, "wb").write(b)
        pi = subprocess.run(["pdfinfo", p], capture_output=True); info = (pi.stderr.decode("utf8", "ignore") + pi.stdout.decode("utf8", "ignore")).replace("\n", " | ")[:200]
        qp = subprocess.run(["qpdf", "--check", p], capture_output=True); q = (qp.stdout.decode("utf8", "ignore") + qp.stderr.decode("utf8", "ignore")).replace("\n", " | ")[:160]
        g = os.path.join(d, "g.pdf"); subprocess.run(["gs", "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=pdfwrite", "-sOutputFile=" + g, p], capture_output=True)
        gp = subprocess.run(["pdfinfo", g], capture_output=True).stdout.decode("utf8", "ignore") if os.path.exists(g) else ""
        import re; m = re.search(r"Pages:\s+(\d+)", gp)
        out.append({"symbol": x["symbol"], "report_id": x["report_id"], "size": len(b), "pdfinfo": info.replace(",", ";"), "qpdf": q.replace(",", ";"), "gs_pages": m.group(1) if m else "0"})
    print(x["symbol"], out[-1]["gs_pages"], flush=True)
os.makedirs("state/intel_audit", exist_ok=True)
w = csv.DictWriter(open("state/intel_audit/empty2.csv", "w", newline=""), list(out[0])); w.writeheader(); w.writerows(out)
