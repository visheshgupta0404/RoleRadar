# RoleRadar

**What should you learn next for a tech job in India?** RoleRadar collects real job ads available from India, extracts the skills they mention, and compares them with the skills you already have, showing the original job text behind every number.

[![CI](https://github.com/visheshgupta0404/RoleRadar/actions/workflows/ci.yml/badge.svg)](https://github.com/visheshgupta0404/RoleRadar/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11--3.14-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-FFF000?logo=duckdb&logoColor=black)

![RoleRadar home page](docs/screenshots/home.png)

## What it does

1. **Pick a career:** 13 tech roles, from frontend and backend to DevOps, data science and ML.
2. **Add your skills:** choose from a categorised skill list.
3. **Get your report:** the top skills to learn next, with links to the exact job ads that mention them.
4. **Export:** a readable report, skill spreadsheets (CSV) and the full job list.

![Skill demand page](docs/screenshots/skill-demand.png)

## Engineering highlights

- **Data pipeline.** Collects job ads from public APIs with pagination, retries and a daily cache guard, then validates, normalises and stores them in SQLite with version history and safe re-imports.
- **Skill extraction.** A skill dictionary with requirement and negation rules (e.g. "no Java needed" is not counted), plus TF-IDF duplicate detection for repeated ads.
- **Evidence first.** Every count links back to the source job text, and dates, expiry and India eligibility are tracked per ad.
- **ML done honestly.** It includes an annotation workspace, a trainable context classifier and an evaluation protocol with train/holdout splits. The model isn't switched on until it has been measured on human-labelled data.
- **Analytics export.** Typed DuckDB and Parquet export, plus data-quality and coverage checks.
- **Production habits.** File locks for concurrent writes, backup and restore, structured logs, and 101 tests. CI runs on Python 3.11–3.14 and includes a Docker smoke test.

## Tech stack

Python (standard library core), SQLite, DuckDB/Parquet, Waitress, vanilla JavaScript/HTML/CSS, Docker, GitHub Actions

## Run it locally

Python 3.11+:

```bash
python -m venv .venv
.venv/Scripts/pip install -e ".[serve,analytics,dev]"   # macOS/Linux: .venv/bin/pip
.venv/Scripts/roleradar --demo
```

Open http://127.0.0.1:8765. Demo mode uses clearly labelled fictional job ads.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Current status

A working local MVP with 400+ India job ads. Skill extraction is rule-based. The ML classifier is built but not yet evaluated on human labels, so no accuracy is claimed.

## More detail

- [Detailed project notes: data sources, coverage, downloads, evaluation](docs/PROJECT_NOTES.md)
- [Architecture and data contracts](docs/ARCHITECTURE.md)
- [HTTP API](docs/API.md)
- [Evaluation protocol](docs/EVALUATION.md)
- [Data sources](docs/SOURCES.md)

Built by **Vishesh Gupta**.
