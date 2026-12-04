"""Parse PAMA month-wise workbook -> state/intel_pama_hist.json {series:{TOTAL_CARS_SALE:{YYYY-MM:v}...}}"""
import openpyxl, re, json, sys, datetime as dt, warnings
warnings.filterwarnings('ignore')
src = sys.argv[1] if len(sys.argv) > 1 else 'state/intel_debug/pama_months.xlsx'
wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
MON = {m: i+1 for i, m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}
want = {'TOTAL CARS': 'CARS', 'TOTAL JEEPS & PICK-UPS': 'JEEPS_PICKUPS', 'TOTAL TRACTORS': 'TRACTORS', 'TOTAL 2/3 WHEELERS': 'TWO_THREE_W', 'TOTAL TRUCKS & BUSES': 'TRUCKS_BUSES'}
out = {}
for ws in wb.worksheets:
    rows = list(ws.iter_rows(values_only=True))
    hdr = None
    for r in rows[:15]:
        cells = [str(x or '') for x in r]
        if sum(bool(re.match(r"\s*[A-Za-z]{3,5}\s*'?\s*\d\d", c)) for c in cells) >= 6: hdr = r; break
    if hdr is None: continue
    cols = {}
    for j, c in enumerate(hdr):
        m = re.match(r"\s*([A-Za-z]{3,5})\s*'?\s*(\d\d)", str(c or ''))
        if m and m.group(1).lower()[:3] in MON: cols[j] = f"{2000+int(m.group(2))}-{MON[m.group(1).lower()[:3]]:02d}"
    for i, r in enumerate(rows):
        b = re.sub(r'\s+', ' ', str(r[1] or '')).strip().upper().replace('JEEPS & PICK-UPS', 'JEEPS & PICK-UPS').replace('PICK-UPS', 'PICK-UPS')
        b = b.replace('TOTAL PICK-UPS', 'TOTAL PICK-UPS')
        key = None
        for k, v in want.items():
            if b == k: key = v
        if b == 'TOTAL' and 'TWO_THREE_W' not in out.get(ws.title, {}): key = 'TWO_THREE_W'
        if not key: continue
        for rr in (r, rows[i+1] if i+1 < len(rows) else None):
            if rr is None: continue
            kind = str(rr[2] or '').strip().lower()
            if kind.startswith('sale'):
                d = out.setdefault(key + '_SALE', {})
                for j, m in cols.items():
                    v = rr[j] if j < len(rr) else None
                    if isinstance(v, (int, float)): d[m] = v
            if kind.startswith('prod'):
                pass
json.dump({'source': 'PAMA month-wise workbook five-years-12.xlsx (pama.org.pk)', 'series': out}, open('state/intel_pama_hist.json', 'w'))
for k, d in out.items(): ks = sorted(d); print(k, len(d), ks[0], ks[-1], [d[x] for x in ks[-4:]])
