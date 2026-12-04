import re, requests, os
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
B = "https://www.askanalyst.com.pk"
out = []
t = requests.get(B + "/databank", headers=H, timeout=40).text
txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S)
txt = re.sub(r'<[^>]+>', ' ', txt); txt = re.sub(r'\s+', ' ', txt)
out.append("PAGE TEXT: " + txt[:3000])
out.append("PAGE LINKS: " + " | ".join(sorted(set(re.findall(r'href="(/[^"#]*)"', t)))[:80]))
js = set(re.findall(r'"(/_next/static/[^"]+\.js)"', t)) | set(re.findall(r'src="(/_next/static/[^"]+\.js)[^"]*"', t))
for j in sorted(js):
    s = requests.get(B + j, headers=H, timeout=40).text
    for m in re.finditer(r'(databank|data-bank|api\.askanalyst\.com\.pk|/api/)', s, re.I):
        a = max(0, m.start() - 120); out.append(f"CTX {j[-18:]} :: {s[a:m.end()+200]!r}")
        if len(out) > 150: break
os.makedirs("state/intel_debug", exist_ok=True)
open("state/intel_debug/aa_probe2.txt", "w").write("\n".join(out)); print("\n".join(out)[:3000])
