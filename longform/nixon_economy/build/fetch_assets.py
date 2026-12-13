"""Fetch everything this cloud container's network blocks. Run on a machine with open internet, from this folder:
    pip install requests
    python fetch_assets.py fred        # refresh chart data from FRED → data/series.json (verified: true)
    python fetch_assets.py files       # download every row of fetch_list.csv whose `direct_url` is filled
    python fetch_assets.py todo        # list footage rows still missing a direct file URL
Then:  python assemble.py --name=nixon_master_final   (only shots whose source changed are re-rendered)
fetch_list.csv: one row per placeholder asset, with the source page and target folder. Open each page, check its rights
("No known restrictions" / public domain), copy the image/video download link into direct_url, and run `files`.
"""
import csv, io, json, sys, datetime as dt
from pathlib import Path
import requests

HERE = Path(__file__).parent
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"

def fred(sid):
    rows = list(csv.DictReader(io.StringIO(requests.get(FRED.format(sid), timeout=60).text)))
    out = {}
    for r in rows:
        v = r.get(sid) or list(r.values())[1]
        if v not in (".", ""):
            out[r[list(r)[0]][:10]] = float(v)
    return out

def annual_mean(s):
    acc = {}
    for d, v in s.items(): acc.setdefault(d[:4], []).append(v)
    return {y: sum(v) / len(v) for y, v in acc.items()}

def refresh_fred():
    p = HERE / "data/series.json"; S = json.loads(p.read_text())
    today = dt.date.today().isoformat()
    cpi = annual_mean(fred("CPIAUCSL"))
    S["cpi"]["data"] = {y: round(100 * (cpi[y] / cpi[str(int(y) - 1)] - 1), 1) for y in S["cpi"]["data"] if str(int(y) - 1) in cpi}
    S["cpi"].update(source=f"FRED CPIAUCSL (BLS CPI-U), annual avg % change, pulled {today}", verified=True)
    un = annual_mean(fred("UNRATE"))
    S["unrate"]["data"] = {y: round(un[y], 1) for y in S["unrate"]["data"] if y in un}
    S["unrate"].update(source=f"FRED UNRATE (BLS), annual avg %, pulled {today}", verified=True)
    m1 = fred("M1SL")   # monthly from 1959; Dec→Dec growth
    dec = {d[:4]: v for d, v in m1.items() if d[5:7] == "12"}
    S["m1"]["data"] = {y: round(100 * (dec[y] / dec[str(int(y) - 1)] - 1), 1) for y in S["m1"]["data"] if y in dec and str(int(y) - 1) in dec}
    S["m1"].update(source=f"FRED M1SL, Dec/Dec % growth, pulled {today}", verified=True)
    jp = annual_mean(fred("EXJPUS"))   # starts Jan 1971; 1949 = 360 fixed by the Dodge Line (keep)
    S["usdjpy"]["data"] = {y: (round(jp[y]) if y in jp and y != "1949" else v) for y, v in S["usdjpy"]["data"].items()}
    S["usdjpy"].update(source=f"FRED EXJPUS annual avg (1949: official 360 parity), pulled {today}", verified=True)
    nx = annual_mean(fred("NETEXP"))   # quarterly SAAR $bn, goods AND services
    S["trade"]["data"] = {y: round(nx[y], 1) for y in S["trade"]["data"] if y in nx}
    S["trade"].update(source=f"FRED NETEXP (BEA net exports of goods & services, $bn SAAR, annual avg), pulled {today}", verified=True)
    last = max(cpi); S["purchasing_power_cents"].update(value=round(100 * cpi["1971"] / cpi[last]),
        source=f"FRED CPIAUCSL: 1971 avg / {last} avg", verified=True)
    S["_note"] = f"FRED-backed series refreshed {today}. gold_stock, gold_price and fx_usd_share are not on FRED: check them by hand (see fetch_list.csv rows DATA-*)."
    p.write_text(json.dumps(S, indent=1, ensure_ascii=False)); print("series.json updated: cpi unrate m1 usdjpy trade purchasing_power")
    print("now: delete out/shots/E*.mp4 for MG shots (or all MG*) and re-run assemble.py")

def files():
    for r in csv.DictReader(open(HERE / "fetch_list.csv")):
        if not r["direct_url"].strip(): continue
        t = HERE / r["target"]; t.parent.mkdir(parents=True, exist_ok=True)
        if t.exists(): print("have", t); continue
        b = requests.get(r["direct_url"], timeout=300, headers={"User-Agent": "research-download"}).content
        t.write_bytes(b); print("saved", t, len(b))
        with open(HERE / "footage/credits.csv", "a", newline="") as f:
            csv.writer(f).writerow([r["asset"], r["what"], r["source_page"], r["license"], dt.date.today().isoformat()])

def todo():
    for r in csv.DictReader(open(HERE / "fetch_list.csv")):
        if not r["direct_url"].strip(): print(f'{r["asset"]:6} {r["shots"]:>3} shots  {r["source_page"]}  ->  {r["target"]}')

if __name__ == "__main__":
    {"fred": refresh_fred, "files": files, "todo": todo}[sys.argv[1] if len(sys.argv) > 1 else "todo"]()
