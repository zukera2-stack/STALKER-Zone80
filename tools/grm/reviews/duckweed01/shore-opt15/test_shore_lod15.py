import math, unittest, tempfile, pathlib, struct, json
from shapely.geometry import box, Polygon
from shapely import union_all
from shore_lod15 import *

class GeometryTests(unittest.TestCase):
    def test_exact_grid_merge(self):
        source=region([box(i/8,j/8,(i+1)/8,(j+1)/8) for i in range(-32,32) for j in range(-32,32)])
        l=select_lods(source)
        self.assertEqual(len(l[0][1]),2)
        self.assertTrue(all(q['pass_qc'] for _,_,q in l))
    def test_holes_islands_and_curved_shore(self):
        a=Polygon([(-4,-2)]+[(i/20,1+.2*math.sin(i/9)) for i in range(-80,81)]+[(4,-2)]).difference(box(-1,-1,1,0))
        s=set_precision(union_all([a,box(-.3,2,.3,2.4)]),GRID)
        l=select_lods(s)
        self.assertTrue(all(q['pass_qc'] for _,_,q in l))
        self.assertTrue(len(l[2][1])<=len(l[1][1])<=len(l[0][1]))
        print('curved synthetic:', [(r,q['triangles'],q['missing_m2'],q['dry_m2']) for r,_,q in l])
    def test_reject_dry_spill(self):
        self.assertFalse(qc(box(-1,-1,1,1),[[(-1,-1),(2,-1),(1,1)]],.5,2)['pass_qc'])
    def test_reject_hole_loss(self):
        s=box(-2,-2,2,2).difference(box(-.5,-.5,.5,.5))
        self.assertFalse(qc(s,triangles(box(-2,-2,2,2)),.1,1)['pass_qc'])
    def test_reject_seam_loss(self):
        s=box(-4,-1,1,1)
        self.assertFalse(qc(s,triangles(box(-3.99,-1,1,1)),.03,.1)['pass_qc'])
    def test_binary_fixture(self):
        with tempfile.TemporaryDirectory() as td:
            r=pathlib.Path(td); src=r/'v14';src.mkdir();(src/'raw').mkdir(); m=(0,'test.paa','test.rvmat')
            ts=triangles(box(-1,-1,1,1)); f=src/'raw'/'shore_test.p3d';f.write_bytes(b'MLOD'+struct.pack('<II',257,1)+lod_bytes(ts,m,1.))
            (src/'layout.json').write_text(json.dumps([['shore_test',0,0,2,4]]))
            old=sha(f);run(src,r/'v15');self.assertEqual(sha(f),old)
            out=(r/'v15'/'raw'/'shore_test.p3d').read_bytes();self.assertEqual(struct.unpack_from('<II',out,4),(257,3))
            self.assertEqual(json.loads((r/'v15'/'report.json').read_text())['lod_triangles'],[2,2,2])
            with self.assertRaises(FileExistsError):run(src,r/'v15')
            run(src,r/'v15_repeat')
            self.assertEqual(out,(r/'v15_repeat'/'raw'/'shore_test.p3d').read_bytes())
            broken=r/'broken.p3d';broken.write_bytes(out[:-1])
            with self.assertRaises(ValueError):verify_written(broken,select_lods(box(-1,-1,1,1)),m)

if __name__=='__main__': unittest.main()
