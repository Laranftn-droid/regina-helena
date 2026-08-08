# -*- coding: utf-8 -*-
"""Reads jobs/history.md and jobs/applications.md and builds the panel data.

Usage: python agent/build-panel.py  ->  writes jobs/panel-data.json and jobs/panel.html
The daily routine runs this after updating the history.

The markdown files are written in the user's own language, so the section
headers and verdict words are matched in English, Portuguese, and Spanish.
"""
import datetime
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY = os.path.join(ROOT, "jobs", "history.md")
APPLICATIONS = os.path.join(ROOT, "jobs", "applications.md")
DATA_OUT = os.path.join(ROOT, "jobs", "panel-data.json")
TEMPLATE = os.path.join(ROOT, "agent", "panel-template.html")
PAGE_OUT = os.path.join(ROOT, "jobs", "panel.html")

# --- multilingual markers -------------------------------------------------
DISCARDED_HEADING = r"###\s*(Discarded|Descartadas|Descartados)"
SECTORS_HEADING = r"##\s*(Sectors explored|Setores explorados|Sectores explorados)"
SENT_HEADING = r"##\s*(Applications sent|Candidaturas enviadas)"
READY_HEADING = r"##\s*(CVs ready|CVs prontos|CV listos)"
VERDICTS = r"\b(Strong|Forte|Fuerte|Viable|Viável|Stretch|Alongado|Ampliado|Discarded|Descartada)\b"
GAP_WORD = r"\b(gaps?|lacunas?|carências?|carencias?|brechas?)\b"
HEADER_CELLS = ("date", "data", "fecha", "#", "company", "empresa")

VERDICT_CANON = {
    "strong": "Strong", "forte": "Strong", "fuerte": "Strong",
    "viable": "Viable", "viável": "Viable",
    "stretch": "Stretch", "alongado": "Stretch", "ampliado": "Stretch",
    "discarded": "Discarded", "descartada": "Discarded",
}

THEMES = [
    ("RevOps / BizOps", r"revenue op|revops|bizops|business op|gtm|crm|pre-?sales|pré-vendas"),
    ("AI & Automation", r"\bai\b|\bia\b|automa|n8n|machine learning|llm"),
    ("Culture & Media", r"museum|museu|cultur|cinema|film|audiovisual|media|content|conteúdo|youtube|streaming"),
    ("Environment", r"environment|ambient|florest|forest|conserva|park|parque|fauna|climate|clima"),
    ("Data & BI", r"\bdata\b|dados|datos|analytics|analítica|\bbi\b|insight|intelligence|inteligência|inteligencia"),
    ("Finance / FP&A", r"fp&a|financ|finanz|budget|orçament|presupuest|controller|controlad"),
    ("Operations", r"process|operat|operaç|operac|partnership|parceria|commercial|comercial"),
]

ARRANGEMENTS = [
    ("Remote", r"100% remot|remoto|remote|home office|teletrabajo"),
    ("Hybrid", r"hybrid|híbrid|hibrid"),
    ("On-site", r"on-?site|presencial|presential"),
]


def classify(text, table, default=""):
    lowered = text.lower()
    for label, pattern in table:
        if re.search(pattern, lowered):
            return label
    return default


def table_rows(block):
    """Data rows of a markdown table (skips header and separator)."""
    rows = []
    for line in block.split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or set("".join(cells)) <= set("-: "):
            continue
        if cells[0].lower() in HEADER_CELLS:
            continue
        rows.append(cells)
    return rows


def first_url(text):
    match = re.search(r"https?://[^\s|)\"]+", text)
    return match.group(0).rstrip(".,;") if match else ""


def gaps(verdict_text):
    """The gap sentence inside the verdict cell, if there is one."""
    match = re.search(GAP_WORD, verdict_text, re.I)
    if not match:
        return ""
    chunk = verdict_text[match.start():].strip(" .;)")
    chunk = re.sub(r"\*+", "", chunk)
    return (chunk[:300] + "…") if len(chunk) > 300 else chunk


def short_verdict(text):
    found = re.findall(VERDICTS, text, re.I)
    if not found:
        return "No verdict"
    # "Viable -> reclassified as Strong" should count as Strong
    picked = found[-1] if re.search(r"reclassif", text, re.I) else found[0]
    return VERDICT_CANON.get(picked.lower(), picked)


def is_date(value):
    return bool(re.match(r"\d{4}-\d{2}-\d{2}", value))


def suggested_and_discarded():
    text = open(HISTORY, encoding="utf-8").read()
    parts = re.split(DISCARDED_HEADING, text, maxsplit=1)
    suggested_block = parts[0]
    discarded_block = re.split(SECTORS_HEADING, parts[-1])[0] if len(parts) > 1 else ""

    suggested = []
    for cells in table_rows(suggested_block):
        if len(cells) < 5 or not is_date(cells[0]):
            continue
        date, company, title, verdict, url = cells[:5]
        suggested.append({
            "date": date,
            "company": company,
            "title": re.sub(r"\s*—.*$", "", title).strip(),
            "detail": title,
            "verdict": short_verdict(verdict),
            "gaps": gaps(verdict),
            "theme": classify(f"{title} {company} {verdict}", THEMES, "Other"),
            "arrangement": classify(title, ARRANGEMENTS, "Unconfirmed"),
            "url": first_url(url),
        })

    discarded = []
    for cells in table_rows(discarded_block):
        if len(cells) < 4 or not is_date(cells[0]):
            continue
        date, company, title, reason = cells[:4]
        discarded.append({
            "date": date,
            "company": company,
            "title": title,
            "reason": reason,
            "theme": classify(f"{title} {company} {reason}", THEMES, "Other"),
            "arrangement": classify(f"{title} {reason}", ARRANGEMENTS),
            "url": first_url(reason) or first_url(title),
        })
    return suggested, discarded


def applications():
    text = open(APPLICATIONS, encoding="utf-8").read()
    block = re.split(SENT_HEADING, text, maxsplit=1)[-1]
    block = re.split(READY_HEADING, block)[0]
    items = []
    for cells in table_rows(block):
        if len(cells) < 8:
            continue
        _, company, job, channel, date, status, updated, next_step = cells[:8]
        cv = re.search(r"`([^`]+\.(?:pdf|docx))`", channel)
        items.append({
            "company": company,
            "title": re.sub(r"\s*—.*$", "", job).strip(),
            "detail": job,
            "date": date,
            "status": re.sub(r"[*🎯]", "", status).strip(),
            "updated": updated,
            "next": next_step,
            "cv": cv.group(1) if cv else "",
            "theme": classify(f"{job} {company}", THEMES, "Other"),
            "arrangement": classify(job, ARRANGEMENTS, "Unconfirmed"),
            "url": first_url(channel),
        })
    return items


def main():
    suggested, discarded = suggested_and_discarded()
    sent = applications()

    sent_urls = {a["url"] for a in sent if a["url"]}
    sent_pairs = {(a["company"], a["title"]) for a in sent}
    for job in suggested:
        job["applied"] = job["url"] in sent_urls or (job["company"], job["title"]) in sent_pairs

    data = {
        "generated_on": datetime.date.today().isoformat(),
        "suggested": sorted(suggested, key=lambda x: x["date"], reverse=True),
        "applications": sorted(sent, key=lambda x: x["date"], reverse=True),
        "discarded": sorted(discarded, key=lambda x: x["date"], reverse=True),
    }

    os.makedirs(os.path.dirname(DATA_OUT), exist_ok=True)
    with open(DATA_OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    template = open(TEMPLATE, encoding="utf-8").read()
    page = template.replace("/*__DATA__*/{}", json.dumps(data, ensure_ascii=False))
    with open(PAGE_OUT, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"{DATA_OUT}: {len(suggested)} suggested, {len(sent)} applications, {len(discarded)} discarded")
    print(f"{PAGE_OUT}: panel built")


if __name__ == "__main__":
    main()
