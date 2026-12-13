"""National Archives catalog helper (catalog.archives.gov public API, no key).
  python nara.py show <naId>                 title, date, creator, use restriction, files
  python nara.py search "<query>" [n]        items with digital files + their use status
  python nara.py get <naId> <target> [k]     download file k (default 0) ONLY if use is Unrestricted
Every download is appended to footage/credits.csv (asset folder, title, catalog URL, rights, date)."""
import csv, datetime as dt, json, sys
from pathlib import Path
import requests

API = "https://catalog.archives.gov/proxy/records/search"
HERE = Path(__file__).parent


def recs(**params):
    r = requests.get(API, params=params, headers={"Accept": "application/json"}, timeout=60).json()
    return [h["_source"]["record"] for h in r["body"]["hits"]["hits"]]


def info(rec):
    use = (rec.get("useRestriction") or {}).get("status", "?")
    acc = (rec.get("accessRestriction") or {}).get("status", "?")
    cre = "; ".join(c.get("heading", "") for c in rec.get("creators", []) or [])[:120]
    date = (rec.get("productionDates") or [{}])[0].get("logicalDate") or rec.get("coverageStartDate", {}).get("logicalDate", "")
    files = [(d.get("objectType"), d.get("objectUrl"), d.get("objectFileSize")) for d in rec.get("digitalObjects", []) or []]
    return dict(naId=rec.get("naId"), title=rec.get("title", "")[:160], date=date, use=use, access=acc, creator=cre, files=files)


def show(naid):
    for rec in recs(naId=naid):
        print(json.dumps(info(rec), indent=1))


def search(q, n=15):
    for rec in recs(q=q, rows=int(n) * 3):
        i = info(rec)
        if i["files"]:
            print(f'{i["naId"]:>10} | {i["use"]:<12} | {i["date"]:<10} | {i["title"][:90]} | {i["files"][0][0]}')


def get(naid, target, k=0):
    rec = recs(naId=naid)[0]; i = info(rec)
    if i["use"] != "Unrestricted":
        sys.exit(f"REFUSED {naid}: use restriction is '{i['use']}'")
    url = i["files"][int(k)][1]
    t = HERE / target; t.parent.mkdir(parents=True, exist_ok=True)
    raw = requests.get(url, timeout=600).content
    if t.suffix.lower() in (".jpg", ".jpeg") and not url.lower().endswith((".jpg", ".jpeg")):
        import io
        from PIL import Image
        Image.open(io.BytesIO(raw)).convert("RGB").save(t, quality=95)   # TIFF/GIF -> JPG for the editor
    else:
        t.write_bytes(raw)
    with open(HERE / "footage/credits.csv", "a", newline="") as f:   # asset_id,file,source_url,license,date_downloaded
        csv.writer(f).writerow([t.parent.name, str(t.relative_to(HERE)), f"https://catalog.archives.gov/id/{naid}",
                                f"NARA use: {i['use']} (U.S. government work); title: {i['title']}; file: {url}", dt.date.today().isoformat()])
    print("saved", t, t.stat().st_size, "|", i["title"][:80])


if __name__ == "__main__":
    {"show": show, "search": search, "get": get}[sys.argv[1]](*sys.argv[2:])
