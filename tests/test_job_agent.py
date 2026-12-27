import csv, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from job_agent import Listing, extract_skills, load_listings, rank, export_csv

class TestExtract(unittest.TestCase):
    def test_extracts_known_skills(self):
        self.assertEqual(set(extract_skills("Python and C++ with SQL")),
                         {"python", "c++", "sql"})
    def test_no_false_positive_substring(self):
        self.assertNotIn("java", extract_skills("javascript only"))
    def test_empty(self):
        self.assertEqual(extract_skills(""), [])

class TestRank(unittest.TestCase):
    def test_best_match_first_and_location_bonus(self):
        listings = [
            Listing("Java Dev", "A", "Munich", "Java Kubernetes AWS"),
            Listing("Python Intern", "B", "Vienna", "Python SQL ETL automation"),
        ]
        for l in listings:
            l.skills = extract_skills(l.text())
        scored = rank(listings, ["python", "sql", "etl"], ["Vienna"])
        self.assertEqual(scored[0][2].company, "B")
        self.assertEqual(set(scored[0][1]), {"python", "sql", "etl"})

    def test_load_json_and_export_csv(self):
        sample = Path(__file__).resolve().parents[1] / "data" / "sample_listings.json"
        listings = load_listings(sample)
        self.assertEqual(len(listings), 6)
        scored = rank(listings, ["python", "c++"], ["Vienna"])
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "out.csv"
            export_csv(scored, out)
            with out.open() as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 6)
            self.assertEqual(rows[0]["rank"], "1")

    def test_load_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "in.csv"
            p.write_text("title,company,location,description,url\nDev,X,Vienna,Python SQL,\n")
            listings = load_listings(p)
            self.assertEqual(listings[0].skills, ["python", "sql"])

if __name__ == "__main__":
    unittest.main()
