# Career Center - Lina · Implementation plan

Date: 2026-12-22

- [x] Profile: structure her CV facts + search lanes in `profile/lina_profile.json`
- [x] Pipeline: normalize, dedupe, cache merge, scoring, rank
- [x] Sources: JobSpy (Indeed/LinkedIn), France Travail API (optional), Adzuna (optional)
- [x] Site: single-file pastel-pink page (tabs, filters, saved, application board, profile)
- [x] Tests: 10 passing (`python -m pytest tests -q`)
- [x] Live run: 345 jobs collected, 120 kept
- [x] GitHub Actions workflow: daily cron + manual dispatch, deploy to Pages
- [x] Master CV: ATS-ready FR version (DOCX + PDF) via `cv/build_docx.cjs` / `cv/build_pdf.py`
- [x] Create GitHub repo, push, enable Pages (https://saadlakr.github.io/linas-internship-7k3f/)
- [x] Unguessable link (repo renamed) + soft passphrase gate

## Follow-ups

- Add France Travail / Adzuna keys as Actions secrets for more reliable cloud sources.
- Optional: weekly digest email.
- Optional: per-job tailored CV/cover letter generator.
