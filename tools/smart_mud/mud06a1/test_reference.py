import unittest, math
import numpy as np
from scipy.integrate import quad
from contact_reference import (geometry, shape, alpha_ref, alpha_parabola, force,
                               root, shear, mesh_force, PROFILES, WHEELS, LOADS)
class ReferenceTests(unittest.TestCase):
    def test_circle_profile(self):
        for u in [.001,.1,.4,.7]:
            self.assertAlmostEqual(float(shape(u,0)),1)
            self.assertAlmostEqual(float(shape(u,1)),0)
            t=np.linspace(-1,1,100)
            self.assertTrue(np.allclose(shape(u,t),shape(u,-t)))
            self.assertTrue(np.all((shape(u,t)>=0)&(shape(u,t)<=1)))
    def test_independent_adaptive_quadrature(self):
        for u in [.01,.1,.3,.5,.7]:
            for n in [.8,1.,1.1,1.3,1.6]:
                # Independent expression in dimensional coordinates with R=1.
                a=math.sqrt(2*u-u*u)
                f=lambda x:max(0.,u-1+math.sqrt(1-x*x))**n
                ref=quad(f,-a,a,epsabs=1e-12,epsrel=1e-11)[0]/(2*a*u**n)
                self.assertAlmostEqual(ref,alpha_ref(u,n),places=7)
    def test_shallow_parabola_limit(self):
        for n in [.8,1.,1.3,1.6]:
            self.assertLess(abs(alpha_ref(1e-5,n)-alpha_parabola(n)),2e-6)
    def test_load_monotonic(self):
        for p in PROFILES.values():
            for R,b in WHEELS:
                fs=[force(R,b,z,p) for z in np.linspace(.001,.7*R,100)]
                self.assertTrue(all(a<b for a,b in zip(fs,fs[1:])))
    def test_root_balance(self):
        count=0
        for p in PROFILES.values():
            for R,b in WHEELS:
                for F in LOADS:
                    z=root(R,b,F,p)
                    if z is None:
                        self.assertLess(force(R,b,.7*R,p),F)
                    else:
                        self.assertLess(abs(force(R,b,z,p)-F),1e-5);count+=1
        self.assertEqual(count,27)
    def test_shear_capacity_bounds_and_reverse(self):
        for p in PROFILES.values():
            R,b=.5,.32;z=.15;L=geometry(R,z)
            limit=p[3]*b*L+force(R,b,z,p)*math.tan(math.radians(p[4]))
            prev=0
            for q in [0,.1,.3,.6,1,10]:
                ref,approx=shear(R,b,z,p,q)
                self.assertGreaterEqual(ref,prev); self.assertLessEqual(ref,limit+1e-8)
                self.assertEqual((ref,approx),shear(R,b,z,p,-q));prev=ref
    def test_mesh_convergence_mean(self):
        p=PROFILES['wet'];R,b,z=.5,.32,.15;F=force(R,b,z,p)
        err=lambda d:np.mean([abs(mesh_force(R,b,z,p,d,k)/F-1) for k in [0,.25,.5,.75]])
        self.assertLess(err(.025),err(.25))
        self.assertLess(err(.0125),.01)
if __name__=='__main__': unittest.main(verbosity=2)
