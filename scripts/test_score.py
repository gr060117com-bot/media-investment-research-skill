"""Local automated tests; no synthetic data is used in the research outputs."""
import unittest
import pandas as pd
import numpy as np
from score import ROOT,load_weights,raw_factors,score,sensitivity

class ScoringTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg,cls.cols=load_weights(ROOT/"data/weights.json")
        cls.f=pd.read_csv(ROOT/"data/fundamentals.csv")
        cls.q=pd.read_csv(ROOT/"data/quotes.csv")
        cls.raw=raw_factors(cls.f,cls.q,"2026-12-18")
        cls.result=score(cls.raw,cls.cfg,cls.cols)
    def test_coverage(self):
        self.assertEqual(len(self.result),12)
        self.assertEqual(len(self.q),240)
        self.assertEqual(self.result.segment.nunique(),4)
    def test_contribution_sum(self):
        self.assertTrue(np.allclose(self.result.score_B,self.result[["contrib_"+c for c in self.cols]].sum(axis=1)))
        self.assertTrue(self.result.score_B.between(0,100).all())
    def test_invalid_market_date(self):
        with self.assertRaises(ValueError):raw_factors(self.f,self.q,"2026-12-17")
    def test_duplicate(self):
        with self.assertRaises(ValueError):raw_factors(pd.concat([self.f,self.f.iloc[[0]]]),self.q,"2026-12-18")
    def test_missing_quotes(self):
        with self.assertRaises(ValueError):raw_factors(self.f,self.q.iloc[1:],"2026-12-18")
    def test_missing_financial(self):
        bad=self.f.copy();bad.loc[0,"core_roe"]=np.nan
        with self.assertRaises(ValueError):raw_factors(bad,self.q,"2026-12-18")
    def test_sensitivity(self):
        s=sensitivity(self.result,self.cfg,self.cols)
        self.assertEqual(len(s),216)
        self.assertTrue(s.score.between(0,100).all())
    def test_pe_zero(self):
        self.assertEqual(float(self.result.set_index("code").loc["300251.SZ","value"]),0)
    def test_reproducibility(self):
        x=score(self.raw.sample(frac=1,random_state=42),self.cfg,self.cols)
        pd.testing.assert_series_equal(x.set_index("code").score_B,self.result.set_index("code").score_B)

if __name__=="__main__":unittest.main(verbosity=2)
