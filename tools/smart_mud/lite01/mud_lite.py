"""Smart Mud Lite: visual rut stamps, no contact solver and no vehicle forces.
SI units. A patch has a constant virtual mud thickness over native solid ground.
"""
from dataclasses import dataclass
import math
from hashlib import sha256

@dataclass(frozen=True)
class Profile:
    depth: float = .15
    width: float = .32
    wall: float = .06
    berm_width: float = .26
    def __post_init__(self):
        if not all(math.isfinite(a) for a in (self.depth,self.width,self.wall,self.berm_width)) or not (0 < self.depth <= .5 and .1 <= self.width <= 2 and 0 < self.wall < self.width/2 and .05 <= self.berm_width <= 2):
            raise ValueError('invalid visual profile')
    @property
    def berm_height(self):
        # Two triangular berms have the same section area as the removed trapezoid.
        return self.depth*(self.width-self.wall)/self.berm_width
    @property
    def reach(self): return self.width/2+self.berm_width
    def height(self,distance):
        """Signed height relative to undisturbed mud surface; bottom=-depth."""
        x=abs(distance); half=self.width/2; floor=half-self.wall
        if x <= floor: return -self.depth
        if x < half: return -self.depth*(half-x)/self.wall
        t=(x-half)/self.berm_width
        return self.berm_height*max(0.,1-abs(2*t-1)) if t<=1 else 0.
    def code(self,distance):
        h=self.height(distance)
        if h<0:
            # Reserve exactly 1 for the flat bottom, never for a wall.
            return 1 if abs(distance)<=self.width/2-self.wall else max(2,128-round(127*-h/self.depth))
        return 128+round(127*h/self.berm_height) if h>0 else 128
    def decode(self,c):
        if c<128: return self.depth*(c-128)/127
        return self.berm_height*(c-128)/127

class Tracks:
    """Lazy one-byte visual cells, not a physical soil database. Rut wins over berm;
    overlapping berms take max, never stack. A repeat is idempotent and order-independent.
    """
    def __init__(self,profile=Profile(),step=.1,tile=16.):
        if not all(math.isfinite(a) for a in (step,tile)) or not (.025<=step<=.25 and 1<=tile<=32):raise ValueError('grid')
        n=round(tile/step)
        if abs(n*step-tile)>1e-8:raise ValueError('nonintegral tile')
        self.profile,self.step,self.n=profile,step,n
        self.tiles={}
    def _index(self,i,j):
        tx,ix=divmod(i,self.n);ty,iy=divmod(j,self.n)
        return (tx,ty),iy*self.n+ix
    def get(self,i,j):
        k,idx=self._index(i,j);v=self.tiles.get(k)
        return v[idx] if v is not None else 128
    def _merge(self,i,j,c):
        if c==128:return False
        k,idx=self._index(i,j);v=self.tiles.get(k)
        old=v[idx] if v is not None else 128
        new=min(old,c) if old<128 or c<128 else max(old,c)
        if new==old:return False
        if v is None:v=self.tiles.setdefault(k,bytearray([128])*(self.n*self.n))
        v[idx]=new
        return True
    def stamp(self,x0,y0,x1,y1):
        """Bounded swept segment. Caller sends movement only, no wheel load or dt.
        Reject large gaps so a teleport cannot draw a long rut. Returns changed cells.
        """
        if not all(math.isfinite(a) and abs(a)<=1e6 for a in (x0,y0,x1,y1)):raise ValueError('position')
        dx,dy=x1-x0,y1-y0;ss=dx*dx+dy*dy
        if ss>1.00000001:raise ValueError('segment > 1m: resample real movement, do not bridge teleport')
        if ss<1e-12:return 0
        s=self.step;r=self.profile.reach;changed=0
        for i in range(math.floor((min(x0,x1)-r)/s),math.floor((max(x0,x1)+r)/s)+1):
            x=(i+.5)*s
            for j in range(math.floor((min(y0,y1)-r)/s),math.floor((max(y0,y1)+r)/s)+1):
                y=(j+.5)*s;t=max(0.,min(1.,((x-x0)*dx+(y-y0)*dy)/ss))
                d=math.hypot(x-x0-t*dx,y-y0-t*dy)
                if d<=r:changed+=self._merge(i,j,self.profile.code(d))
        return changed
    def digest(self):
        h=sha256()
        for k,v in sorted(self.tiles.items()):h.update(f'{k[0]},{k[1]}:'.encode());h.update(v)
        return h.hexdigest()
    def counts(self):
        return {k:sum(sum(test(c) for c in v) for v in self.tiles.values()) for k,test in [('bottom',lambda c:c==1),('wall',lambda c:1<c<128),('berm',lambda c:c>128)]}
