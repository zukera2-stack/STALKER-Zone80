import unittest, random, math, hashlib
from dataclasses import replace
from soil_core import Soil,Cell,Stamp,Field,step,footprint_inv_width,residual_impulse,compression_resistance

class SoilTests(unittest.TestCase):
    def setUp(self):
        self.s=Soil(compaction_gain=0);self.c=Cell();self.b=footprint_inv_width(.25,.4)
    def runload(self,p,dt=.01,T=3.,c=None,s=None,b=None):
        c=c or self.c;s=s or self.s;b=b or self.b
        for i in range(round(T/dt)):
            r=step(s,c,p,b,dt,slip_speed=.1);c=r.state
        return r
    def test_width(self):
        self.assertAlmostEqual(self.b,6.5)
        with self.assertRaises(ValueError):footprint_inv_width(0,1)
    def test_loading(self):
        rs=[self.runload(p) for p in (5000,15000,30000,60000,120000,300000)]
        self.assertTrue(all(a.z<=b.z and a.state.plastic<=b.state.plastic for a,b in zip(rs,rs[1:])))
        self.assertTrue(all(r.z<=self.c.depth for r in rs))
        self.assertGreater(rs[-1].hard_pa,0)
    def test_wet(self):
        dry=self.runload(30000,c=Cell(moisture=0));wet=self.runload(30000,c=Cell(moisture=1))
        self.assertGreater(wet.z,dry.z)
    def test_wider_tire(self):
        s=replace(self.s,kc=20000)
        a=self.runload(30000,s=s,b=footprint_inv_width(.2,.4));b=self.runload(30000,s=s,b=footprint_inv_width(.4,.4))
        # Equal pressure, Bekker cohesive term smaller for wide contact. Equal load differs.
        self.assertGreaterEqual(b.z,a.z)
        f=3000
        a=self.runload(f/(.2*.4),s=s,b=footprint_inv_width(.2,.4));b=self.runload(f/(.4*.4),s=s,b=footprint_inv_width(.4,.4))
        self.assertLess(b.z,a.z)
    def test_history(self):
        r=self.runload(30000);c=r.state
        u=step(self.s,c,0,self.b,1,contact=False)
        self.assertEqual(u.state,c);self.assertEqual(u.z,c.plastic);self.assertLess(u.z,r.z)
        low=step(self.s,c,1000,self.b,1)
        self.assertAlmostEqual(low.state.plastic,c.plastic)
        high=self.runload(50000,c=c)
        self.assertGreater(high.state.plastic,c.plastic)
    def test_no_contact(self):
        r=step(self.s,self.c,50000,self.b,1,contact=False,slip_speed=10)
        self.assertEqual(r.state,self.c);self.assertEqual(r.tau_pa,0)
    def test_dry_solid(self):
        c=Cell(depth=0);r=step(self.s,c,1e5,self.b,1,slip_speed=1)
        self.assertEqual(r.state,c);self.assertEqual(r.hard_pa,1e5);self.assertEqual(r.z,0)
    def test_damping(self):
        r=step(self.s,self.c,2000,self.b,.01,normal_speed=.2)
        self.assertEqual(r.pressure_pa,0)
    def test_shear(self):
        a=step(self.s,self.c,20000,self.b,.2,slip_speed=1)
        b=step(self.s,self.c,20000,self.b,.2,slip_speed=-1)
        self.assertEqual(a,b);self.assertGreater(a.tau_pa,0)
        u=step(self.s,a.state,20000,self.b,.1,slip_speed=None)
        self.assertEqual(u.tau_pa,0);self.assertEqual(u.state.shear_m,a.state.shear_m)
    def test_convergence_frozen_coefficients(self):
        a=self.runload(30000,dt=.1,T=1);b=self.runload(30000,dt=.01,T=1)
        self.assertAlmostEqual(a.state.plastic,b.state.plastic,places=10)
    def test_moisture_transition(self):
        a=self.runload(30000,c=Cell(moisture=0))
        b=self.runload(30000,c=replace(a.state,moisture=1))
        self.assertGreaterEqual(b.state.plastic,a.state.plastic)
    def test_volume(self):
        c=self.runload(30000).state
        self.assertAlmostEqual(c.plastic,c.reservoir+c.compressed+c.berm)
    def test_impulse(self):
        for v in [(0,0),(2,0),(-2,1),(1e-10,0)]:
            j=residual_impulse(20000,v,.1,300)
            self.assertLessEqual(sum(a*b for a,b in zip(j,v)),0)
            final=[a+b/300 for a,b in zip(v,j)]
            self.assertLessEqual(math.hypot(*final),math.hypot(*v)+1e-12)
    def test_resistance(self):
        a=compression_resistance(self.s,self.c,.25,.4,.1)
        b=compression_resistance(self.s,self.c,.25,.4,.2)
        self.assertGreater(b,a);self.assertEqual(compression_resistance(self.s,self.c,.25,.4,.1,a),0)
        self.assertEqual(compression_resistance(self.s,Cell(depth=0),.25,.4,.1),0)
    def test_zero_dt(self):
        self.assertEqual(step(self.s,self.c,50000,self.b,0,slip_speed=1).state,self.c)
    def test_invalid(self):
        for p in (float('nan'),float('inf'),-1):
            with self.assertRaises(ValueError):step(self.s,self.c,p,self.b,.1)
        with self.assertRaises(ValueError):step(self.s,self.c,100,self.b,-1)
        with self.assertRaises(ValueError):Soil(shear_k=0)
        with self.assertRaises(ValueError):Cell(plastic=.5)
    def test_random_invariants(self):
        rng=random.Random(8220)
        for i in range(5000):
            c=Cell(depth=rng.uniform(.01,1),moisture=rng.random())
            p=rng.uniform(0,500000);dt=rng.uniform(0,2)
            r=step(self.s,c,p,rng.uniform(1,12),dt,slip_speed=rng.uniform(-5,5),normal_speed=rng.uniform(-3,3))
            self.assertTrue(0<=r.state.plastic<=r.z<=c.depth)
            self.assertTrue(0<=r.pressure_pa<=p and r.hard_pa>=0)
            self.assertAlmostEqual(r.state.plastic,r.state.reservoir+r.state.compressed)

class FieldTests(unittest.TestCase):
    def setUp(self):
        self.st=[Stamp((0,0),'a',1000,.4,6,.1),Stamp((0,0),'b',1000,.4,6,.2),Stamp((64,-1),'c',1000,1,6,.3)]
    def test_determinism(self):
        a,b=Field(),Field();a.apply(1,self.st,.1);b.apply(1,list(reversed(self.st)),.1)
        self.assertEqual(a.snapshot(),b.snapshot())
    def test_dedup(self):
        a,b=Field(),Field();a.apply(1,self.st,.1);b.apply(1,self.st+self.st,.1)
        self.assertEqual(a.snapshot(),b.snapshot())
        with self.assertRaises(ValueError):a.apply(1,self.st,.1)
    def test_conflict_atomic(self):
        a=Field();before=a.snapshot()
        with self.assertRaises(ValueError):a.apply(1,self.st+[replace(self.st[0],force_n=999)],.1)
        self.assertEqual(a.snapshot(),before)
    def test_overlap(self):
        a,b=Field(),Field();a.apply(1,[self.st[0]],.5);b.apply(1,self.st[:2],.5)
        self.assertGreater(b.cells[(0,0)].plastic,a.cells[(0,0)].plastic)
    def test_roundtrip(self):
        a=Field();a.apply(1,self.st,.5);a.move_reservoir((0,0),(0,1),.01);b=Field.restore(a.snapshot())
        self.assertEqual(a.snapshot(),b.snapshot());a.apply(2,self.st,.1);b.apply(2,self.st,.1)
        self.assertEqual(a.snapshot(),b.snapshot())
    def test_solid_no_allocation(self):
        a=Field(default=Cell(depth=0));a.apply(1,self.st,.1);self.assertEqual(a.cells,{})
    def test_transfer(self):
        a=Field();a.apply(1,self.st,.5)
        total=lambda:sum(c.reservoir+c.berm+c.compressed-c.plastic for c in a.cells.values())
        self.assertAlmostEqual(total(),0);m=a.move_reservoir((0,0),(0,1),100)
        self.assertGreater(m,0);self.assertAlmostEqual(total(),0)
        self.assertEqual(a.move_reservoir((0,0),(0,1),100),0)
    def test_sparse(self):
        a=Field();a.apply(1,[Stamp((-1000000,1000000),'far',1000,1,6)],.1)
        self.assertEqual(len(a.cells),1)
    def test_invalid_restore(self):
        a=Field();a.apply(1,self.st,.1)
        import json
        d=json.loads(a.snapshot());d['cells'].append(d['cells'][0]);
        with self.assertRaises(ValueError):Field.restore(json.dumps(d))

if __name__=='__main__':unittest.main(verbosity=2)
