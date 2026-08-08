# Regina Helena — your job-search consultant

**🇧🇷 [Leia em português](README.pt-BR.md) · 🇪🇸 [Léelo en español](README.es.md)**

An agent that looks for jobs for you every day, assesses each one honestly against your real CV, writes a short report, and tailors a CV per job.

It is not a job alert. Three things make the difference:

- **It is critical.** It would rather give you 2 good jobs than 5 mediocre ones, and on a thin day it writes "nothing today" instead of padding the report.
- **It does not make things up.** Every generated CV is audited line by line against your `resume-base.md`. If a job asks for something you don't have, it says so — it does not write it into the CV.
- **It learns from you.** You reply 👍/👎 per job and that becomes a rule. After two weeks, the search is yours.

It runs on [Claude Code](https://claude.com/claude-code), in your own account, on your machine.

---

## How it works

The engine is a handful of markdown files that Claude reads as instructions, plus two Python scripts. There is no server and no database — your data stays in local files.

**Two search fronts, every day.** The *anchor* front (60–70% of the effort) searches what your CV already supports. The *exploratory* front (30–40%) picks one new sector per day, crossing your hobbies with your transferable skills, and looks for a plausible way in. The exploratory front is where the surprises come from — the jobs you would never have searched for yourself.

**Three verdicts, one of which is a refusal.** Each job gets `Strong`, `Viable`, or `Stretch`. Everything else is discarded and recorded with the reason, so the same job is never re-assessed next week. A `Stretch` only makes the report if the agent can *name* the bridge between you and the job.

**The anti-hallucination rule.** `profile/resume-base.md` is the source of truth. The agent may reorder, reword, and emphasize — it may not invent a skill, inflate a title, or create a number. Every CV is audited line by line before delivery, and any claim without an origin is removed. Its counterpart matters just as much: when a requirement *looks* like a gap, the agent asks before assuming, because a CV usually under-describes what someone actually does.

**Feedback becomes rules.** Say "liked 1 and 3, not 2" and the agent infers the pattern behind it — sector, seniority, work arrangement, contract type — and writes it to `jobs/feedback.md`. The next search reads those rules first.

**A visual panel.** `python agent/build-panel.py` turns your history into a dashboard: suggested jobs with verdicts and gaps, applications with the CV used and the date, and every discard with its reason.

## What you need

- [Claude Code](https://claude.com/claude-code)
- Your own Claude subscription (Pro or Max) or API billing — **the search runs in your account and the usage is yours**
- Python 3 and Git

The daily search runs several searches and page reads per round, so it consumes real usage. On a Pro plan that eats into your limit; if you plan to run it daily, Max is more comfortable.

## Setup

```bash
git clone https://github.com/Laranftn-droid/regina-helena.git my-search
```

```bash
cd my-search && pip install python-docx requests
```

Open the folder in Claude Code and run:

```
/start
```

It interviews you, reads your CV, fills in `profile/profile.md` and `profile/resume-base.md`, and builds your target-company list. Set aside about 30 minutes and answer properly — the quality of every future search depends on that conversation.

**Languages:** the instructions are written in English so there is a single source of truth, but the agent replies in whatever language you write to it in, and `/start` sets your working files up in English, Portuguese, or Spanish.

## The daily cycle

| You do | What happens |
|---|---|
| Run the daily search (or leave it scheduled) | A report lands in `jobs/reports/report-YYYY-MM-DD.md`, 5 jobs max |
| Reply "liked 1 and 3, not 2" | The pattern becomes a rule in `jobs/feedback.md` and the next search shifts |
| `/tailor-cv 1` | A CV tailored to that job, in .docx and PDF, audited against your resume-base |
| Apply (always you, by hand) | Tell the agent and it updates `jobs/applications.md` |
| `python agent/build-panel.py` | Rebuilds the visual panel |

To run it on its own every day, ask Claude Code to schedule a task that executes `agent/daily-search.md`.

## Layout

```
CLAUDE.md               project rules — persona, anti-hallucination, privacy
agent/
  daily-search.md       the daily routine prompt (the heart of the project)
  sources-and-targets.md  your target companies — ADAPT THIS FILE
  build-panel.py        builds the visual panel from your history
  panel-template.html   panel layout, translated into en/pt/es
  linkedin-inbox.py     optional: pulls LinkedIn job alerts from Outlook
templates/{en,pt-BR,es}/  blank working files, copied by /start
.claude/skills/
  start/                onboarding
  tailor-cv/            CV generation with the anti-hallucination audit
```

After `/start`, three more folders appear — `profile/`, `jobs/`, `resumes/` — and **those stay on your machine only.**

## Privacy

`.gitignore` already excludes `profile/`, `jobs/`, `resumes/`, and auth caches. That is deliberate: those files hold your name, contact details, **pay**, and your whole application history.

If you publish changes of your own, check `git status` before committing. Git keeps whatever was committed even after you delete the file.

The agent never applies on your behalf, never logs into any site, and never automates a logged-in session — not least because that is what gets LinkedIn accounts restricted.

## Making it yours

The project was born for one specific search (operations and data, with a passion for cinema and wildlife conservation, between Brazil and Spain). To fit it to you:

- `agent/sources-and-targets.md` — swap in your own companies
- `CLAUDE.md` — adjust the persona if you want a different tone
- `agent/daily-search.md` — change the sources if you search in another country

## License

MIT.
