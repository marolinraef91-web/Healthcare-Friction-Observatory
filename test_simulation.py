import unittest
import numpy as np
from simulation import run_reference,run_simpy,metrics
class Tests(unittest.TestCase):
    def test_queue(self):
        d=run_reference([0,0,1],[10,10,10],1)
        np.testing.assert_allclose(d.start,[0,10,20])
    def test_capacity(self):
        d=run_reference([0,0,1],[10,10,10],3)
        np.testing.assert_allclose(d.start,[0,0,1])
    def test_utilization(self):
        d=run_reference([0],[60],1)
        self.assertAlmostEqual(metrics(d,1)['utilization_open_pct'],12.5)
    def test_engine_equivalence(self):
        try: import simpy
        except ImportError: self.skipTest('SimPy not installed')
        a=[0,0,1,2,15]; s=[10,10,5,3,4]
        np.testing.assert_allclose(run_reference(a,s,2),run_simpy(a,s,2))
if __name__=='__main__': unittest.main()
