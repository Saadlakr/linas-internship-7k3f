# Career Center - Lina

A personal, pastel-pink career corner for Lina: a hosted page that refreshes
itself on a schedule, pulls fresh jobs around Paris (Île-de-France), scores
them against her CV and shows the best matches with a plain-French "why this
suits you" line.

- Live: https://saadlakr.github.io/linas-internship-7k3f/
- Repo: https://github.com/Saadlakr/linas-internship-7k3f

## How it works

- `pipeline/run.py` collects jobs from JobSpy (Indeed / LinkedIn) and, when
  API keys are configured, from France Travail and Adzuna.
- Jobs are normalised, de-duplicated, scored against `profile/lina_profile.json`
  and cached in `data/jobs_cache.json`.
- `pipeline/build_site.py` renders `site/template.html` + the job data into
  `site/index.html`, a single self-contained page.
- GitHub Actions (`.github/workflows/refresh.yml`) runs the pipeline every
  morning and deploys `site/` to GitHub Pages.

## Local use

```bat
run_local.cmd
```

Then open `site/index.html`.

## Optional API keys

Set these as GitHub Actions secrets (or local env vars) to enable the
official job APIs, which are more reliable from the cloud than scraping:

| Variable | Source |
|---|---|
| `FRANCE_TRAVAIL_CLIENT_ID` / `FRANCE_TRAVAIL_CLIENT_SECRET` | https://francetravail.io (free app) |
| `ADZUNA_APP_ID` / `ADZUNA_APP_KEY` | https://developer.adzuna.com (free) |

Without them, the site still runs on JobSpy results and the cache.

## Privacy

The published page contains only Lina's first name, her profile pitch and
public job listings. Saved jobs and the application tracker live in her
browser (localStorage). The CV itself is not published: her phone and email
live in `cv/contact.local.json`, which is gitignored, and the generated CV
files stay local too.
