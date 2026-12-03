#!/usr/bin/env python3
"""Profile the raw files in data/raw/ (read-only) and fill the marked blocks in
data/dataset_card.md and docs/design/normalization.md.

Run from the repository root:  python3 data/profile_raw.py
Raw files are never modified.
"""
import os, re, sys, glob, datetime
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(ROOT, "data", "raw")
CARD = os.path.join(ROOT, "data", "dataset_card.md")
NORM = os.path.join(ROOT, "docs", "design", "normalization.md")

# If a column is matched wrongly, name it here, e.g. {"weight": "Body weight (kg)"}
# keys: cow, region, breed, stage, weight, milk, and for each nutrient <N>_in / <N>_req / <N>_gap
OVERRIDE = {}

MISSING = {"", "na", "n/a", "nan", "null", "none", "-", "--", "?"}
PII = re.compile(r"(name|phone|tel|mobile|email|nid|national|passport|gps|latitude|longitude|lat\b|lon\b|address|village|cell|farmer|owner|respondent)", re.I)
NUTRIENTS = {"DM": ["dry matter", "dm"], "WATER": ["water"], "CP": ["protein", "cp"], "ME": ["energy", "me", "mj"]}

def load(path):
    if path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path, dtype=str, keep_default_na=False)
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding_errors="replace")

def is_missing(v): return str(v).strip().lower() in MISSING
def num(v):
    try: float(str(v).strip().replace(",", "")); return True
    except ValueError: return False
def norm(v): return re.sub(r"[^a-z0-9]", "", str(v).lower())
def toks(h): return set(re.findall(r"[a-z0-9]+", h.lower()))
def md(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows: out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    return "\n".join(out)

def profile(name, df):
    n = len(df); res = {"rows": n, "cols": len(df.columns), "items": []}
    items = res["items"]
    miss = {c: int(df[c].map(is_missing).sum()) for c in df.columns}
    tot_miss = sum(miss.values()); worst = sorted(miss.items(), key=lambda x: -x[1])[:5]
    items.append(f"{tot_miss} missing values in {sum(1 for v in miss.values() if v)} of {len(df.columns)} columns"
                 + (" (most: " + ", ".join(f"{c}: {v}" for c, v in worst if v) + ")" if tot_miss else ""))
    items.append(f"{int(df.duplicated().sum())} exact duplicate rows")
    for c in df.columns:
        if re.search(r"(^id$|_id$|\bid\b|code|tag)", c, re.I):
            d = int(df[c][~df[c].map(is_missing)].duplicated().sum())
            items.append(f"{d} duplicate values in identifier column '{c}'")
    ws = int(sum(df[c].map(lambda v: isinstance(v, str) and v != v.strip()).sum() for c in df.columns))
    items.append(f"{ws} cells with leading or trailing spaces")
    for c in df.columns:
        vals = df[c][~df[c].map(is_missing)]
        if len(vals) == 0: continue
        isn = vals.map(num)
        if 0 < isn.sum() < len(vals) and isn.mean() >= 0.8:
            items.append(f"column '{c}': {int((~isn).sum())} non-numeric entries among mostly numeric values (numbers stored as text)")
        if not isn.all() and vals.nunique() <= max(30, n // 4):
            groups = {}
            for v in vals: groups.setdefault(norm(v), set()).add(v.strip())
            multi = {k: s for k, s in groups.items() if len(s) > 1}
            if multi:
                ex = "; ".join("/".join(sorted(s)) for s in list(multi.values())[:2])
                items.append(f"column '{c}': {len(multi)} value(s) written in more than one spelling (e.g. {ex})")
        if isn.mean() >= 0.8:
            x = pd.to_numeric(vals[isn].str.replace(",", ""), errors="coerce")
            neg = int((x < 0).sum())
            if neg: items.append(f"column '{c}': {neg} negative values")
            q1, q3 = x.quantile(.25), x.quantile(.75); iqr = q3 - q1
            out = int(((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).sum()) if iqr > 0 else 0
            if out: items.append(f"column '{c}': {out} outliers (beyond 1.5 × IQR)")
        dt = vals.map(lambda v: bool(re.fullmatch(r"\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}", v.strip())))
        if dt.sum() >= max(3, len(vals) // 2):
            items.append(f"column '{c}': {int(dt.sum())} date-like values stored as text (convert to DATE)")
    res["pii"] = [c for c in df.columns if PII.search(c)]
    return res

def pick(headers, any_tokens=(), all_tokens=(), none_tokens=()):
    for h in headers:
        t = toks(h); low = h.lower()
        ok_any = not any_tokens or any((a in low) if " " in a else (a in t) for a in any_tokens)
        if ok_any and all(a in low for a in all_tokens) and not any(x in low for x in none_tokens):
            return h

def guess(headers):
    g = {}
    g["cow"] = pick(headers, ["id", "cow", "tag", "code", "no"], none_tokens=["breed"])
    g["region"] = pick(headers, ["region", "zone", "area", "location"])
    g["breed"] = pick(headers, ["breed"])
    g["stage"] = pick(headers, ["lactation", "stage", "period"])
    g["weight"] = pick(headers, ["weight", "bw"], none_tokens=["metabolic", "metabolizable", "gap"])
    g["milk"] = pick(headers, ["milk"], none_tokens=["gap", "attain"])
    for k, kw in NUTRIENTS.items():
        g[k + "_in"] = pick(headers, kw, ["intake"]) or pick(headers, kw, ["current"])
        g[k + "_req"] = pick(headers, kw, ["req"])
        g[k + "_gap"] = pick(headers, kw, ["gap"])
    g.update(OVERRIDE)
    return g

def samples(df, g):
    k = 5; sub = df.head(k).copy()
    sub.insert(0, "row_no", range(1, len(sub) + 1))
    cowc = g.get("cow")
    cid = (lambda r: r[cowc] if cowc else r["row_no"])
    wide = [c for c in [g.get("cow"), g.get("region"), g.get("breed"), g.get("stage"), g.get("weight"), g.get("milk")] if c]
    for n in NUTRIENTS:
        wide += [g.get(n + "_in"), g.get(n + "_req"), g.get(n + "_gap")]
    wide = [c for c in dict.fromkeys(wide) if c]
    if not any(g.get(n + "_in") for n in NUTRIENTS):
        return None
    out = {}
    out["UNF"] = md(sub[wide].to_dict("records"), wide)
    long = []
    for _, r in sub.iterrows():
        for n in NUTRIENTS:
            if g.get(n + "_in") or g.get(n + "_req"):
                long.append({"cow": cid(r), "nutrient": n, "intake": r.get(g.get(n + "_in"), ""), "requirement": r.get(g.get(n + "_req"), ""),
                             "weight": r.get(g.get("weight"), ""), "region": r.get(g.get("region"), ""), "breed": r.get(g.get("breed"), ""), "stage": r.get(g.get("stage"), "")})
    out["1NF"] = md(long[:5], list(long[0].keys())) + "\n\n_(first 5 of %d rows; %d cows × %d nutrients)_" % (len(sub) * len(NUTRIENTS), len(sub), len(NUTRIENTS))
    cow = [{"cow": cid(r), "weight": r.get(g.get("weight"), ""), "region": r.get(g.get("region"), ""), "breed": r.get(g.get("breed"), ""), "stage": r.get(g.get("stage"), "")} for _, r in sub.iterrows()]
    req = [{"cow": x["cow"], "nutrient": x["nutrient"], "intake": x["intake"], "requirement": x["requirement"]} for x in long[:5]]
    out["2NF"] = "**COW**\n\n" + md(cow, list(cow[0].keys())) + "\n\n**NUTRIENT_REQUIREMENT**\n\n" + md(req, list(req[0].keys()))
    def ids(col):
        vals = list(dict.fromkeys(df[col].map(str.strip))) if col else []
        return {v: i + 1 for i, v in enumerate(vals)}
    reg, brd, stg = ids(g.get("region")), ids(g.get("breed")), ids(g.get("stage"))
    cow3 = [{"cow_tag": x["cow"], "weight_kg": x["weight"], "region_id": reg.get(x["region"].strip(), ""), "breed_id": brd.get(x["breed"].strip(), ""), "stage_id": stg.get(x["stage"].strip(), "")} for x in cow]
    parts = ["**COW**\n\n" + md(cow3, list(cow3[0].keys()))]
    for nm, d, c in (("REGION", reg, "region_name"), ("BREED", brd, "breed_name"), ("LACTATION_STAGE", stg, "stage_name")):
        if d: parts.append(f"**{nm}** ({len(d)} distinct)\n\n" + md([{nm.lower().split('_')[0] + "_id": i, c: v} for v, i in list(d.items())[:5]], [nm.lower().split('_')[0] + "_id", c]))
    parts.append("**NUTRIENT_REQUIREMENT** (cow_id and nutrient_id are the ids of the cow and nutrient rows above)\n\n" + md(req, list(req[0].keys())))
    out["3NF"] = "\n\n".join(parts)
    return out

def fill(path, block, text):
    s = open(path, encoding="utf-8").read()
    pat = re.compile(r"(<!-- BEGIN:%s -->).*?(<!-- END:%s -->)" % (block, block), re.S)
    if not pat.search(s): print("marker", block, "not found in", path); return
    open(path, "w", encoding="utf-8").write(pat.sub(lambda m: m.group(1) + "\n" + text.strip() + "\n" + m.group(2), s))

def main():
    files = sorted(glob.glob(os.path.join(RAW, "*.csv")) + glob.glob(os.path.join(RAW, "*.xlsx")) + glob.glob(os.path.join(RAW, "*.xls")))
    if not files: sys.exit("No .csv/.xlsx files in data/raw/. Download the datasets there first.")
    size, pii, qual, samp, total = [], [], [], None, 0
    for f in files:
        name = os.path.basename(f); df = load(f); total += len(df)
        p = profile(name, df)
        st = os.stat(f)
        size.append({"file": f"`{name}`", "format": os.path.splitext(name)[1][1:].upper(), "size": f"{st.st_size/1024:.1f} KB",
                     "records": p["rows"], "columns": p["cols"], "file date": datetime.date.fromtimestamp(st.st_mtime).isoformat()})
        pii.append(f"- `{name}`: " + (("columns that look personal and must be anonymised or dropped: " + ", ".join(f"`{c}`" for c in p["pii"])) if p["pii"] else "no column name looks like personal data (names, phones, IDs). Check the values by eye as well."))
        qual.append(f"### `{name}` ({p['rows']} records, {p['cols']} columns)\n\n" + "\n".join("- " + i for i in p["items"]))
        g = guess(list(df.columns))
        print(f"\n{name}: matched columns ->", {k: v for k, v in g.items() if v})
        if samp is None:
            samp = samples(df, g)
    fill(CARD, "SIZE", md(size, ["file", "format", "size", "records", "columns", "file date"]) + f"\n\n**Total records across files: {total}**" + ("" if total >= 500 else " (below the 500 required: add the second dataset)"))
    fill(CARD, "PII", "\n".join(pii))
    fill(CARD, "QUALITY", "\n\n".join(qual))
    if samp:
        for k, v in samp.items(): fill(NORM, k, v)
    else:
        print("\nNo nutrient intake columns matched, so normalization samples were not written. Set OVERRIDE at the top of the script.")
    print("\nUpdated data/dataset_card.md" + (" and docs/design/normalization.md" if samp else ""))

if __name__ == "__main__":
    main()
