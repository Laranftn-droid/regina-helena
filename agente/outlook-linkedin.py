# -*- coding: utf-8 -*-
"""Coleta alertas de vaga do LinkedIn no Outlook (Microsoft Graph) e alimenta
vagas/inbox-linkedin.md para a rotina diaria avaliar.

Autenticacao: device-code flow com o app publico oficial "Microsoft Graph
Command Line Tools" (client id da Microsoft — nao requer registro de app).
A senha nunca passa por aqui; o token fica em agente/.msal_cache.json
(arquivo local sensivel — nao compartilhar esta pasta).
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
OUT_PATH = os.path.join(BASE, "..", "vagas", "inbox-linkedin.md")
HIST_PATH = os.path.join(BASE, "..", "vagas", "historico.md")

CLIENT_ID = "14d82eec-204b-4c2f-b7e8-296a70dab67e"  # Microsoft Graph Command Line Tools (publico)
AUTHORITY = "https://login.microsoftonline.com/consumers"
SCOPES = ["Mail.Read"]
DAYS = 7
SENDERS = {
    "jobalerts-noreply@linkedin.com",
    "jobs-noreply@linkedin.com",
    "jobs-listings@linkedin.com",
}
# Digests tipo "hiring trends" chegam por messages-noreply e nao trazem link de
# vaga — so o nome das empresas no assunto. Esse remetente e' 90% ruido (visitas
# ao perfil, aniversarios, sugestoes de conexao), entao o filtro real e' o
# assunto, nao o remetente.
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
digests = {}  # (data, assunto) -> remetente; alertas que nao trazem link de vaga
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
        # Digest tipo "hiring trends": os botoes apontam para a busca por
        # empresa, nao para a vaga. Nao da para extrair ID — registrar o
        # assunto para a rotina diaria avaliar na mao.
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
    return f'- [ ] {date} - (sem link de vaga) assunto: "{subject}" [{sender}]'


# Dedupe por data+assunto: o mesmo digest repetido noutro dia volta a ser
# registrado (as empresas citadas podem ter aberto vagas novas).
new_digests = [
    digest_line(date, subject, sender)
    for (date, subject), sender in sorted(digests.items(), reverse=True)
    if digest_line(date, subject, sender).replace("- [ ] ", "") not in out_text
]

if not os.path.exists(OUT_PATH):
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(
            "# Inbox LinkedIn (alertas de vaga via Outlook)\n\n"
            "Gerado por `agente/outlook-linkedin.py`. A rotina diaria avalia cada link "
            "nao marcado com o filtro critico padrao e marca a caixinha ao processar "
            "(aprovada -> relatorio; reprovada -> historico com motivo).\n"
        )

lines = []
if new:
    lines.append(f"\n## Coleta de {datetime.date.today().isoformat()}\n")
    for jid, (date, subject) in sorted(new.items(), key=lambda item: item[1][0], reverse=True):
        lines.append(
            f'- [ ] {date} - https://www.linkedin.com/jobs/view/{jid} (alerta: "{clean(subject)}")'
        )

if new_digests:
    lines.append(f"\n## Digests sem link de vaga — {datetime.date.today().isoformat()}\n")
    lines.append(
        "> Alertas do LinkedIn que nao trazem link direto de vaga (ex. \"hiring trends\", "
        "cujos botoes apontam para a busca por empresa). A rotina diaria avalia na mao: "
        "abrir o quadro de vagas de cada empresa citada no assunto e aplicar o filtro critico "
        "padrao. Marcar a caixinha ao processar.\n"
    )
    lines.extend(new_digests)

if lines:
    with open(OUT_PATH, "a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(
        f"{len(new)} vaga(s) nova(s) e {len(new_digests)} digest(s) sem link "
        "adicionado(s) em vagas/inbox-linkedin.md"
    )
else:
    print("Nenhuma vaga nova nos alertas do LinkedIn.")
