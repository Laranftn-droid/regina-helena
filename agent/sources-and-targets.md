# Sources and target companies — checked first by the daily search

> **This file is meant to be adapted.** What ships here is the structure plus a few real examples; the company list has to reflect *your* sectors. The daily search fetches these boards **directly** before falling back to a generic Google search. Reason: catch the job the day it opens, not a week later when it is already closed.
>
> Everything here is **public browsing** — no login, no bulk scraping.

## Building your list

1. List 15–25 companies you would like to work for, crossing the sectors in your `profile.md`.
2. For each, find the **official job board** (not the LinkedIn page): usually an ATS. Common ones: Greenhouse (`job-boards.greenhouse.io/company`), Lever (`jobs.lever.co/company`), Workday, Ashby, Factorial, and — in Brazil — Gupy (`company.gupy.io`) and InHire (`company.inhire.app`).
3. Record it in the table below with a note on what the company usually posts.
4. Mark the 2 or 3 most important as **TARGET** — those get checked every run.

| Company | Job board (fetch this) | Notes |
|---------|------------------------|-------|
| (example) Globo | https://globo.gupy.io | Posts remote business/data roles regularly |
| | | |

## Aggregators by field

Fill in according to your sectors. Examples of specialized aggregators:

| Field | Source | Notes |
|-------|--------|-------|
| Culture and museums (BR) | trabalhenacultura.substack.com/archive, clickmuseus.com.br | **Always confirm the deadline at the source** — the aggregator lags |
| International remote | remotive.com/api/remote-jobs, remoteok.com/api, weworkremotely.com | Open JSON feeds |
| Public-sector exams (BR) | pciconcursos.com.br, concursosnobrasil.com | Weekly check |
| General (BR) | gupy.io, vagas.com.br, infojobs.com.br, indeed.com.br | Generic search |
| General (ES) | infojobs.net, englishjobs.es, indeed.es | Generic search |

## Tricks for when a board blocks reading

Several ATS platforms are SPAs that return 403 to WebFetch. Before giving up, look for the public route they use themselves:

**Workday** — the page blocks, but the API answers a POST. The pattern is `https://{tenant}.wd{N}.myworkdayjobs.com/wday/cxs/{tenant}/{siteId}/jobs`, where `tenant` and `siteId` come from the public board URL:

```bash
curl -s -X POST "https://{tenant}.wd1.myworkdayjobs.com/wday/cxs/{tenant}/{siteId}/jobs" \
  -H "Content-Type: application/json" \
  -d '{"appliedFacets":{},"limit":20,"offset":0,"searchText":""}'
```

**InHire** — the public embed route answers without login and returns work arrangement and contract type **confirmed at the source**, which settles the "is it really fully remote?" test:

```bash
curl -s -H "X-Tenant: {tenant}" "https://api.inhire.app/job-posts/public/pages"
curl -s -H "X-Tenant: {tenant}" "https://api.inhire.app/job-posts/public/pages/{jobId}"
```

**LinkedIn** — the recommendations feed is logged-in and not reachable. But an **individual job is public by ID**: `https://www.linkedin.com/jobs/view/{ID}` is fetchable without login. Read them one at a time, never in bursts.

## Closed jobs to watch for reopening

Strong-fit jobs that closed before you applied. Check for recurrence each run; if they reopen, present them again.

| Company | Job | Closed on | Notes |
|---------|-----|-----------|-------|
| | | | |

## Rules that still apply

- No login anywhere; no automating a logged-in session; no bulk scraping.
- Public WebFetch, one page at a time, is fine.
- Confirm the deadline and status on the institution's own page before presenting.
- Never repeat a job already in `jobs/history.md`.
