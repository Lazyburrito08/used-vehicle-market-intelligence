import csv,json,sqlite3,statistics,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class TestAnalysis(unittest.TestCase):
 def setUp(self):
  self.meta=json.loads((ROOT/"outputs/summary.json").read_text())
  self.conn=sqlite3.connect(ROOT/"outputs/market.sqlite")
 def tearDown(self):self.conn.close()
 def test_counts(self):
  a=self.meta["audit"];self.assertEqual(list(a.values()),sorted(a.values(),reverse=True))
  self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0],a["sample_rows"])
 def test_bounds(self):
  self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM listings WHERE price NOT BETWEEN 1500 AND 100000 OR mileage NOT BETWEEN 1 AND 300000 OR age NOT BETWEEN 0 AND 50").fetchone()[0],0)
 def test_median_and_sample(self):
  prices=[r[0] for r in self.conn.execute("SELECT price FROM listings")]
  self.assertEqual(statistics.median(prices),self.meta["metrics"]["median_price"])
  with (ROOT/"data/listings_clean.csv").open() as f:self.assertEqual(sum(1 for r in csv.DictReader(f)),len(prices))
 def test_sql(self):
  script=(ROOT/"sql/analysis.sql").read_text()
  for s in script.split(";"):
   if s.strip() and "SELECT" in s.upper(): self.conn.execute(s).fetchall()
 def test_no_identifiers(self):
  cols={r[1] for r in self.conn.execute("PRAGMA table_info(listings)")}
  self.assertFalse(cols & {"id","vin","url","description","lat","long","model"})
if __name__=="__main__":unittest.main()
