# -*- coding: utf-8 -*-
"""Collects LinkedIn job alerts from Outlook (Microsoft Graph) and feeds
jobs/linkedin-inbox.md for the daily routine to assess.

Auth: device-code flow using the official public app "Microsoft Graph
Command Line Tools" (Microsoft client id — no app registration needed).
Your password never passes through here; the token is cached in
agent/.msal_cache.json (sensitive local file — gitignored, never share it).
"""
import datetime
import json
import os
import re
import sys

import msal
import requests

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(BASE, ".msal_cache.json")
OUT_PATH = os.path.join(BASE, "..", "jobs", "linkedin-inbox.md")
HIST_PATH = os.path.join(BASE, "..", "jobs", "history.md")

CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph Command Line Tools (publico)
AUTHORITY = "https://login.microsoftonline.com/consumers"
SCOPES = ["Mail.Read"]
DAYS = 7
SENDERS = {
    "jobalerts-noreply@linkedin.com",
    "jobs-noreply@linkedin.com",
    "jobs-listings@linkedin.com",
}
# "Hiring trends" digests arrive from messages-noreply and carry no job link —
# only company names in the subject. That sender is 90% noise (profile views,
# birthdays, connection suggestions), so the real filter is the subject line,
# not the sender. The regex matches EN/PT/ES subjects.
HIRING_SUBJECT = re.compile(
    r"(?i)\bhiring\b|hired roles|job opening|are hiring|contratando|\bvagas?\b"
)

cache = msal.SerializableTokenCache()
if os.path.exists(CACHE_PATH):
    with open(CACHE_PATH, encoding="utf-8") as f:
        cache.deserialize(f.read())

app = msal.PublicClientApplication(CLIENT_ID, authority=AUTHORITY, token_cache=cache)

accounts = app.get_accounts()
result = app.acquire_token_silent(SCOPES, account=accounts[0]) if accounts else None
if not result:
    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        sys.exit("Erro ao iniciar o login: " + json.dumps(flow, indent=2))
    print(">>> LOGIN NECESSARIO <<<")
    print(flow["message"], flush=True)
    result = app.acquire_token_by_device_flow(flow)

if not result or "access_token" not in result:
    sys.exit("Falha na autenticacao: " + str((result or {}).get("error_description")))

if cache.has_state_changed:
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        f.write(cache.serialize())

since = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=DAYS)
since_str = since.strftime("%Y-%m-%dT%H:%M:%SZ")
headers = {"Authorization": "Bearer " + result["access_token"]}
url = (
    "https://graph.microsoft.com/v1.0/me/messages"
    f"?$filter=receivedDateTime ge {since_str}"
    "&$select=subject,from,receivedDateTime,body"
    "&$top=50&$orderby=receivedDateTime desc"
)

messages = []
while url and len(messages) < 200:
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    messages.extend(data.get("value", []))
    url = data.get("@odata.nextLink")

def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()[:90]


job_ids = {}
digests = {}  # (date, subject) -> sender; alerts that carry no job link
for msg in messages:
    sender = ((msg.get("from") or {}).get("emailAddress") or {}).get("address", "").lower()
    if "linkedin.com" not in sender:
        continue
    date = str(msg["receivedDateTime"])[:10]
    subject = clean(msg.get("subject", ""))
    body = (msg.get("body") or {}).get("content", "") or ""
    ids = re.findall(r"/jobs/view/(\d+)", body)
    if ids:
        if sender in SENDERS:
            for jid in ids:
                job_ids.setdefault(jid, (date, subject))
    elif HIRING_SUBJECT.search(subject):
        # "Hiring trends" digest: the buttons point at a company search, not at
        # a job, so there is no ID to extract — record the subject for the daily
        # routine to assess by hand.
        digests.setdefault((date, subject), sender)

seen = set()
for path in (OUT_PATH, HIST_PATH):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            seen |= set(re.findall(r"/jobs/view/(\d+)", f.read()))

out_text = ""
if os.path.exists(OUT_PATH):
    with open(OUT_PATH, encoding="utf-8") as f:
        out_text = f.read()

new = {jid: meta for jid, meta in job_ids.items() if jid not in seen}
def digest_line(date, subject, sender):
    return f'- [ ] {date} - (no job link) subject: "{subject}" [{sender}]'


# Dedupe by date+subject: the same digest on a later day is recorded again
# (the companies it names may have opened new roles since).
new_digests = [
    digest_line(date, subject, sender)
    for (date, subject), sender in sorted(digests.items(), reverse=True)
    if digest_line(date, subject, sender).replace("- [ ] ", "") not in out_text
]

if not os.path.exists(OUT_PATH):
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(
            "# LinkedIn inbox (job alerts via Outlook)\n\n"
            "Generated by `agent/linkedin-inbox.py`. The daily routine assesses every "
            "unchecked link with the standard critical filter and ticks the box once "
            "processed (approved -> report; rejected -> history with the reason).\n"
        )

lines = []
if new:
    lines.append(f"\n## Collected on {datetime.date.today().isoformat()}\n")
    for jid, (date, subject) in sorted(new.items(), key=lambda item: item[1][0], reverse=True):
        lines.append(
            f'- [ ] {date} - https://www.linkedin.com/jobs/view/{jid} (alert: "{clean(subject)}")'
        )

if new_digests:
    lines.append(f"\n## Digests with no job link — {datetime.date.today().isoformat()}\n")
    lines.append(
        "> LinkedIn alerts with no direct job link (e.g. \"hiring trends\", whose buttons "
        "point at a company search). The daily routine assesses these by hand: open the "
        "job board of each company named in the subject and apply the standard critical "
        "filter. Tick the box once processed.\n"
    )
    lines.extend(new_digests)

if lines:
    with open(OUT_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(
        f"{len(new)} new job(s) and {len(new_digests)} link-less digest(s) "
        "added to jobs/linkedin-inbox.md"
    )
else:
    print("Nenhuma vaga nova nos alertas do LinkedIn.")
