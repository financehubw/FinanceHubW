"""The FinanceHub Sunday Brief: emails newsletter subscribers once a week through Brevo (free plan: 300 emails a day).

Runs in GitHub Actions (newsletter.yml), Sundays. Steps:
  1. read sign-ups from the Supabase table newsletter_signups (service key, read-only use)
  2. add them to the Brevo list "FinanceHubW Sunday Brief" (Brevo keeps unsubscribes and never mails them again)
  3. build the issue from the repo's own data: the week's most-watched real-footage clip, the other new clips,
     where markets closed (site/ticker.json) and the latest Daily edition
  4. create a Brevo campaign to that list and send it (Brevo adds the unsubscribe link)

Needs GitHub secrets BREVO_API_KEY and SUPABASE_SERVICE_ROLE_KEY. Without them it only writes a preview to
logs/brief_preview.html and exits cleanly, so nothing breaks before the account exists.
Runs once per ISO week: social/brief_sent.json records each sent issue.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import os
import sys
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SUPABASE_URL = "https://neztjdajraekjmipcbgj.supabase.co"
SITE = "https://financehubw-site.vercel.app"
LIST_NAME = "FinanceHubW Sunday Brief"
SENT = ROOT / "social" / "brief_sent.json"
PREVIEW = ROOT / "logs" / "brief_preview.html"
BREVO = "https://api.brevo.com/v3"


def load(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


# ---------------------------------------------------------------- content
def week_clips(today: dt.date) -> list[dict]:
    vids = load(ROOT / "social" / "yt_stats.json", {}).get("videos", [])
    since = (today - dt.timedelta(days=7)).isoformat()
    clips = [v for v in vids if (v.get("file") or "").startswith("clip_") and v.get("posted", "")[:10] >= since]
    if not clips:  # quiet week: fall back to the all-time best real-footage clips
        clips = [v for v in vids if (v.get("file") or "").startswith("clip_")]
    return sorted(clips, key=lambda v: -v.get("views", 0))[:4]


def clean(title: str) -> str:
    return title.replace("#Shorts", "").strip()


def build(today: dt.date) -> tuple[str, str]:
    clips = week_clips(today)
    tick = load(ROOT / "site" / "ticker.json", {})
    daily = sorted(load(ROOT / "site" / "daily.json", {}).get("editions", []), key=lambda e: e.get("date", ""))[-1:]
    top = clips[0] if clips else None
    subject = f"Sunday Brief: {clean(top['title'])}" if top else f"The FinanceHub Sunday Brief, {today:%-d %b %Y}"
    e = html.escape
    p = 'style="margin:0 0 14px;font:16px/1.55 Georgia,serif;color:#1d1b19"'
    h2 = 'style="margin:28px 0 8px;font:600 13px/1.3 Arial,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#b8402a"'
    parts = [f'<p style="margin:0 0 4px;font:600 12px Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#8a8278">'
             f'The FinanceHub Sunday Brief · {today:%-d %B %Y}</p>']
    if top:
        url = f"https://www.youtube.com/shorts/{top['id']}"
        parts += [f'<h1 style="margin:6px 0 14px;font:700 26px/1.2 Georgia,serif;color:#1d1b19">{e(clean(top["title"]))}</h1>',
                  f'<a href="{url}"><img src="https://i.ytimg.com/vi/{top["id"]}/hqdefault.jpg" width="480" alt="{e(clean(top["title"]))}" '
                  f'style="display:block;width:100%;max-width:480px;border:0;margin:0 0 12px"></a>',
                  f'<p {p}>This week\'s most-watched clip, with {top.get("views", 0):,} views so far. '
                  f'<a href="{url}" style="color:#b8402a">Watch it on YouTube</a>.</p>']
    if len(clips) > 1:
        parts.append(f'<p {h2}>More real footage this week</p>')
        parts += [f'<p {p}><a href="https://www.youtube.com/shorts/{c["id"]}" style="color:#1d1b19">{e(clean(c["title"]))}</a></p>'
                  for c in clips[1:]]
    if tick.get("items"):
        parts.append(f'<p {h2}>Where markets closed{(", " + e(tick["updated"])) if tick.get("updated") else ""}</p>')
        rows = "".join(f'<tr><td style="padding:4px 12px 4px 0;font:14px Arial,sans-serif;color:#5a534c">{e(i["label"])}</td>'
                       f'<td style="padding:4px 12px 4px 0;font:600 14px Arial,sans-serif">{e(i["value"])}</td>'
                       f'<td style="padding:4px 0;font:14px Arial,sans-serif;color:{"#1f7a4a" if not i["change"].startswith("-") else "#b8402a"}">{e(i["change"])}</td></tr>'
                       for i in tick["items"])
        parts.append(f'<table cellpadding="0" cellspacing="0" style="margin:0 0 14px">{rows}</table>')
    if daily:
        d = daily[0]
        parts += [f'<p {h2}>The Daily</p>', f'<p {p}><strong>{e(d.get("title", ""))}</strong>: {e(d.get("summary", ""))} '
                  f'<a href="{SITE}/#magazine" style="color:#b8402a">Read the slides</a>.</p>']
    parts.append(f'<p style="margin:28px 0 0;font:12px/1.5 Arial,sans-serif;color:#8a8278">Educational content, not financial advice. '
                 f'You get this because you signed up at <a href="{SITE}" style="color:#8a8278">financehubw-site.vercel.app</a>. '
                 f'<a href="{{{{ unsubscribe }}}}" style="color:#8a8278">Unsubscribe</a></p>')
    body = ('<!doctype html><html><body style="margin:0;background:#f4f1ec"><table width="100%" cellpadding="0" cellspacing="0">'
            '<tr><td align="center" style="padding:24px 12px"><table width="560" cellpadding="0" cellspacing="0" '
            'style="max-width:560px;background:#ffffff"><tr><td style="padding:28px">' + "".join(parts) +
            '</td></tr></table></td></tr></table></body></html>')
    return subject[:150], body


# ---------------------------------------------------------------- sending
def signups(key: str) -> list[str]:
    r = requests.get(f"{SUPABASE_URL}/rest/v1/newsletter_signups", timeout=30,
                     params={"select": "email", "unsubscribed_at": "is.null", "consent": "is.true"},
                     headers={"apikey": key, "Authorization": f"Bearer {key}"})
    r.raise_for_status()
    return sorted({row["email"].strip().lower() for row in r.json() if row.get("email")})


def brevo(method: str, path: str, key: str, **kw):
    r = requests.request(method, BREVO + path, timeout=30, headers={"api-key": key, "accept": "application/json"}, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"Brevo {method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.content else {}


def list_id(key: str) -> int:
    for l in brevo("GET", "/contacts/lists?limit=50", key).get("lists", []):
        if l.get("name") == LIST_NAME:
            return l["id"]
    folders = brevo("GET", "/contacts/folders?limit=10", key).get("folders", [])
    fid = folders[0]["id"] if folders else brevo("POST", "/contacts/folders", key, json={"name": "FinanceHubW"})["id"]
    return brevo("POST", "/contacts/lists", key, json={"name": LIST_NAME, "folderId": fid})["id"]


def main() -> None:
    today = dt.date.today()
    week = f"{today.isocalendar()[0]}-W{today.isocalendar()[1]:02d}"
    subject, body = build(today)
    PREVIEW.parent.mkdir(exist_ok=True)
    PREVIEW.write_text(body, encoding="utf-8")
    bkey, skey = os.environ.get("BREVO_API_KEY", ""), os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
    if not (bkey and skey):
        print(f"Preview only ({PREVIEW}): add BREVO_API_KEY and SUPABASE_SERVICE_ROLE_KEY secrets to send. Subject: {subject}")
        return
    sent = load(SENT, {"issues": []})
    if any(i.get("week") == week for i in sent["issues"]) and os.environ.get("FORCE") != "1":
        print(f"Already sent for {week}; nothing to do.")
        return
    emails = signups(skey)
    if not emails:
        print("No subscribers yet; nothing sent.")
        return
    lid = list_id(bkey)
    for em in emails:  # updateEnabled keeps existing contacts; Brevo never mails someone who unsubscribed
        brevo("POST", "/contacts", bkey, json={"email": em, "listIds": [lid], "updateEnabled": True})
    sender = {"name": "FinanceHubW", "email": os.environ.get("BREVO_SENDER_EMAIL") or "financehubw@gmail.com"}
    camp = brevo("POST", "/emailCampaigns", bkey, json={
        "name": f"Sunday Brief {week}", "subject": subject, "sender": sender, "htmlContent": body,
        "recipients": {"listIds": [lid]}, "inlineImageActivation": False})
    brevo("POST", f"/emailCampaigns/{camp['id']}/sendNow", bkey)
    sent["issues"].append({"week": week, "date": today.isoformat(), "campaign": camp["id"], "subject": subject,
                           "contacts": len(emails)})
    SENT.write_text(json.dumps(sent, indent=1) + "\n", encoding="utf-8")
    print(f"Sent '{subject}' to list {lid} ({len(emails)} sign-ups), campaign {camp['id']}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # noqa: BLE001
        print(f"::error::Sunday Brief failed: {e}")
        sys.exit(1)
