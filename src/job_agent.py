"""Rank job listings against a candidate profile. Stdlib only.

Personal showcase project: parses listings in a common JSON/CSV shape,
extracts skills, scores fit, and exports a ranked CSV. No scraping of any
site and no third-party data — sample data is bundled.
"""
from __future__ import annotations
import argparse, csv, json, re, sys
from dataclasses import dataclass, field
from pathlib import Path

SKILL_LEXICON = [
    "python", "c++", "sql", "etl", "machine learning", "computer vision",
    "opencv", "nlp", "rest api", "rest apis", "git", "docker", "linux",
    "pandas", "numpy", "pytorch", "tensorflow", "javascript", "typescript",
    "java", "kubernetes", "aws", "azure", "gcp", "automation", "llm",
    "rag", "data pipeline", "data pipelines", "testing", "agile",
]

@dataclass
class Listing:
    title: str
    company: str
    location: str = ""
    description: str = ""
    url: str = ""
    skills: list[str] = field(default_factory=list)

    def text(self) -> str:
        return f"{self.title} {self.description}".lower()

def extract_skills(text: str, lexicon=SKILL_LEXICON) -> list[str]:
    low = text.lower()
    found = []
    for skill in lexicon:
        # word-ish boundary; handles c++ specially
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, low):
            found.append(skill)
    return found

def load_listings(path: str | Path) -> list[Listing]:
    p = Path(path)
    if p.suffix.lower() == ".json":
        rows = json.loads(p.read_text(encoding="utf-8"))
    elif p.suffix.lower() == ".csv":
        with p.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    else:
        raise ValueError(f"Unsupported file type: {p.suffix} (use .json or .csv)")
    listings = []
    for r in rows:
        listing = Listing(
            title=str(r.get("title", "")).strip(),
            company=str(r.get("company", "")).strip(),
            location=str(r.get("location", "")).strip(),
            description=str(r.get("description", "")).strip(),
            url=str(r.get("url", "")).strip(),
        )
        listing.skills = extract_skills(listing.text())
        listings.append(listing)
    return listings

def score_listing(listing: Listing, profile_skills: list[str],
                  preferred_locations: list[str] | None = None) -> tuple[float, list[str]]:
    profile = {s.lower() for s in profile_skills}
    matched = [s for s in listing.skills if s in profile]
    if not listing.skills:
        score = 0.0
    else:
        # Coverage of the listing's skills, plus a small bonus per match
        # so listings asking for more of your stack rank higher.
        score = len(matched) / len(listing.skills) + 0.05 * len(matched)
    if preferred_locations and any(
        loc.lower() in listing.location.lower() for loc in preferred_locations
    ):
        score += 0.2
    return round(score, 4), matched

def rank(listings, profile_skills, preferred_locations=None):
    scored = []
    for listing in listings:
        score, matched = score_listing(listing, profile_skills, preferred_locations)
        scored.append((score, matched, listing))
    scored.sort(key=lambda t: (-t[0], t[2].company, t[2].title))
    return scored

def export_csv(scored, path: str | Path) -> None:
    with Path(path).open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "score", "title", "company", "location",
                    "matched_skills", "all_skills", "url"])
        for i, (score, matched, listing) in enumerate(scored, 1):
            w.writerow([i, score, listing.title, listing.company, listing.location,
                        "; ".join(matched), "; ".join(listing.skills), listing.url])

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Rank job listings against your profile.")
    ap.add_argument("input", help="Listings file (.json or .csv)")
    ap.add_argument("--skills", default="python,c++,sql,etl,machine learning,computer vision,automation,git,rest apis",
                    help="Comma-separated profile skills")
    ap.add_argument("--location", default="Vienna", help="Preferred location (bonus)")
    ap.add_argument("--out", default="ranked_jobs.csv", help="Output CSV path")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args(argv)

    listings = load_listings(args.input)
    profile = [s.strip() for s in args.skills.split(",") if s.strip()]
    scored = rank(listings, profile, [args.location] if args.location else None)
    export_csv(scored, args.out)
    print(f"Ranked {len(scored)} listings -> {args.out}\n")
    for i, (score, matched, l) in enumerate(scored[:args.top], 1):
        print(f"{i:>2}. [{score:.2f}] {l.title} @ {l.company} ({l.location})")
        print(f"    matched: {', '.join(matched) or '-'}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
