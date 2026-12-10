"""Build a public-safe copy of the dashboard in site/: same leads, with emails and phone numbers masked.

Names, roles, companies and venue details stay; any email or phone anywhere in the data is masked,
e.g. dohaatlanta@gmail.com -> d•••@gmail.com and (404) 234-1560 -> (404) •••-1560.
"""
import json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SRC, OUT = os.path.join(ROOT, "dashboard"), os.path.join(ROOT, "site")

EMAIL = re.compile(r"([A-Za-z0-9])[\w.+-]*@([\w-]+\.[\w.-]+)")
PHONE = re.compile(r"\(?\b(\d{3})\)?[\s.-]*\d{3}[\s.-]*(\d{4})\b")

def mask(v):
    if isinstance(v, str):
        v = EMAIL.sub(lambda m: f"{m.group(1)}•••@{m.group(2)}", v)
        return PHONE.sub(lambda m: f"({m.group(1)}) •••-{m.group(2)}", v)
    if isinstance(v, list):
        return [mask(x) for x in v]
    if isinstance(v, dict):
        return {k: (v[k] if k in ("record_url", "url", "id", "filed", "lat", "lng") else mask(v[k])) for k in v}
    return v

def main():
    import sys
    d = json.load(open(os.path.join(SRC, "leads.json")))
    full = "--no-mask" in sys.argv  # publish full contacts (keep the site password-protected)
    out = d if full else dict(meta=dict(d["meta"], masked=True), leads=mask(d["leads"]))
    blob = json.dumps(out, separators=(",", ":"), ensure_ascii=False)
    leftover = [] if full else re.findall(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", blob.replace("•••@", "X"))
    assert not [x for x in leftover if not x.startswith("X")], leftover[:5]
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    open(os.path.join(OUT, "leads.json"), "w", encoding="utf-8").write(blob)
    shutil.copy(os.path.join(SRC, "index.html"), OUT)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print("site/ written:", len(out["leads"]), "leads,", "full contacts" if full else "contacts masked")

if __name__ == "__main__":
    main()
