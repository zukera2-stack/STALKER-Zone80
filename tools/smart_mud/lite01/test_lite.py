import math, json, time, unittest
from mud_lite import Profile, Tracks
class QA(unittest.TestCase):
    def test_profile(self):
        p=Profile();self.assertEqual(p.height(0),-p.depth);self.assertEqual(p.height(.16),0);self.assertAlmostEqual(p.height(.29),p.berm_height);self.assertAlmostEqual(p.height(p.reach),0)
    def test_area(self):
        p=Profile();dx=.00001;n=round(p.reach/dx);v=[p.height((i+.5)*dx) for i in range(n)];removed=-2*dx*sum(min(x,0) for x in v);added=2*dx*sum(max(x,0) for x in v);self.assertAlmostEqual(removed,added,places=7)
    def test_water_only_bottom(self):
        p=Profile();self.assertEqual(p.code(0),1);self.assertEqual(p.code(.1),1);self.assertTrue(1<p.code(.101)<128);self.assertGreater(p.code(.29),128)
    def test_repeat(self):
        t=Tracks();self.assertGreater(t.stamp(0,0,.5,0),0);d=t.digest();self.assertEqual(t.stamp(0,0,.5,0),0);self.assertEqual(t.digest(),d)
    def test_reverse(self):
        a,b=Tracks(),Tracks();a.stamp(0,0,.5,0);b.stamp(.5,0,0,0);self.assertEqual(a.digest(),b.digest())
    def test_cross(self):
        a,b=Tracks(),Tracks();x=(-.4,0,.4,0);y=(0,-.4,0,.4);a.stamp(*x);a.stamp(*y);b.stamp(*y);b.stamp(*x);self.assertEqual(a.digest(),b.digest());self.assertEqual(a.get(0,0),1)
    def test_stationary(self):
        t=Tracks();self.assertEqual(t.stamp(1,1,1,1),0);self.assertFalse(t.tiles)
    def test_boundary(self):
        t=Tracks();t.stamp(15.7,0,16.3,0);self.assertEqual(t.get(159,0),1);self.assertEqual(t.get(160,0),1)
    def test_negative(self):
        t=Tracks();t.stamp(-.4,-.01,.4,-.01);self.assertEqual(t.get(-1,-1),1);self.assertEqual(t.get(0,-1),1)
    def test_teleport(self):
        t=Tracks();d=t.digest();self.assertRaises(ValueError,t.stamp,0,0,10,0);self.assertEqual(t.digest(),d)
    def test_bad_input(self):
        self.assertRaises(ValueError,Tracks,Profile(),.07);self.assertRaises(ValueError,Profile,depth=float('nan'));self.assertRaises(ValueError,Tracks().stamp,0,0,float('nan'),0)
    def test_no_accumulation(self):
        t=Tracks();t.stamp(-.5,0,.5,0);v=t.get(0,2);self.assertGreater(v,128);t.stamp(-.5,0,.5,0);self.assertEqual(v,t.get(0,2))

def bench():
    t=Tracks();p=Profile();start=time.perf_counter();changed=0
    for i in range(1000):
        x=i*.4;changed+=t.stamp(x,0,x+.4,0)
    sec=time.perf_counter()-start
    return dict(stamps=1000,distance_m=400,step_m=t.step,changed_cell_writes=changed,tiles=len(t.tiles),tile_payload_bytes=sum(map(len,t.tiles.values())),elapsed_s=sec,mean_us_per_stamp=sec*1000,classes=t.counts(),section_removed_m2=p.depth*(p.width-p.wall),section_deposited_m2=p.berm_height*p.berm_width)
if __name__=='__main__':
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(QA))
    if not r.wasSuccessful():raise SystemExit(1)
    result=dict(tests=r.testsRun,passed=r.testsRun,benchmark=bench());print(json.dumps(result,indent=2));open('results.json','w').write(json.dumps(result,indent=2)+'\n')
