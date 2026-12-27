# Job Listing Agent

A small Python tool that ranks job listings against a candidate profile, so the best-fitting roles surface first instead of scrolling every posting by hand.

> Personal showcase project, built from scratch with public/sample data only. It does not scrape any job site.

## What it does
- Parses listings in JSON or CSV (`title, company, location, description, url`)
- Extracts skills from each description using a curated skill lexicon (word-boundary matching, so "Java" does not match "JavaScript")
- Scores fit: skill coverage + per-match bonus + preferred-location bonus
- Prints a ranked shortlist and exports a ranked CSV

## Stack
Python 3.10+, standard library only — no dependencies to install.

## Run it
```bash
python3 src/job_agent.py data/sample_listings.json
python3 src/job_agent.py data/sample_listings.json --skills "python,c++,sql,etl" --location Vienna --out ranked_jobs.csv
```

## Example output
```
Ranked 6 listings -> ranked_jobs.csv

 1. [1.25] Working Student Python / AI Automation @ ExampleTech Vienna (Vienna, Austria)
    matched: python, sql, etl, rest apis, git, automation
 2. [1.20] Data Engineering Intern @ DataWorks (Vienna, Austria)
    matched: python, sql, etl, automation
 3. [0.90] Computer Vision Intern @ VisionLab (Graz, Austria)
    matched: python, machine learning, computer vision
 4. [0.70] Junior C++ Software Engineer @ Example Systems (Vienna, Austria)
    matched: c++, git
```

## Architecture
```
data/sample_listings.json   sample input (fictional companies)
src/job_agent.py            load -> extract skills -> score -> rank -> export
tests/test_job_agent.py     unittest suite (extraction, ranking, IO)
```

## Tests
```bash
python3 -m unittest discover -s tests -v
```

## What it demonstrates
Python data handling (JSON/CSV), text processing with regex, scoring/ranking logic, CLI design with `argparse`, and unit testing.

## Licence
MIT — see [LICENSE](LICENSE).
