import unittest,json
import numpy as np
import pandas as pd
from public_screen import ROOT,F4,F6,load_snapshot,apply_weights

class PublicTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x=load_snapshot(ROOT/'data/public_sw_snapshot.csv')
        cls.cfg=json.loads((ROOT/'data/weights.json').read_text())
    def test_coverage(self):
        self.assertEqual(len(self.x),129)
        self.assertEqual(self.x.reason4.eq('').sum(),122)
        self.assertEqual(self.x.reason6.eq('').sum(),59)
        self.assertEqual(self.x.proxy_segment.nunique(),4)
    def test_no_missing_or_st(self):
        for fs,c in [(F4,'reason4'),(F6,'reason6')]:
            z=self.x[self.x[c].eq('')]
            self.assertFalse(z[fs].isna().any().any())
            self.assertFalse(z.is_st.any())
    def test_rank_weights(self):
        for fs,c in [(F4,'reason4'),(F6,'reason6')]:
            z=apply_weights(self.x[self.x[c].eq('')],fs,self.cfg)
            self.assertTrue(np.allclose(z[[f+'_w' for f in fs]].sum(axis=1),1))
            self.assertTrue(np.allclose(z[[f+'_contrib' for f in fs]].sum(axis=1),z.score_B))
            self.assertTrue(z.score_B.between(0,100).all())
    def test_permutation(self):
        x=self.x[self.x.reason4.eq('')]
        a=apply_weights(x,F4,self.cfg).set_index('code')
        b=apply_weights(x.sample(frac=1,random_state=42),F4,self.cfg).set_index('code')
        pd.testing.assert_series_equal(a.score_B,b.score_B)
    def test_same_pool_comparison(self):
        x=self.x[self.x.reason6.eq('')]
        a=apply_weights(x,F4,self.cfg)
        b=apply_weights(x,F6,self.cfg)
        self.assertEqual(set(a.code),set(b.code))
        self.assertEqual(len(a),59)
if __name__=='__main__':unittest.main(verbosity=2)
