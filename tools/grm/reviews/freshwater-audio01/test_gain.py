# Reference model of engine controller expressions (not native runtime).
def factor(x,a,b):return max(0,min(1,(x-a)/(b-a)))
def frog(hour,coast,alt=1):
 d=hour/24
 return factor(coast,.01,.3)*factor(alt,45,5)*(factor(d,.15,.19)*factor(d,.32,.27)+factor(d,.75,.80)*factor(d,.95,.89))
assert all(frog(h,0)==0 for h in range(24))
assert frog(5,.5)>0 and frog(20,.5)>0 and frog(12,.5)==0 and frog(0,.5)==0
assert frog(20,.5,50)==0
assert all(0<=frog(h/60,.5)<=1 for h in range(1440))
print('PASS: twilight gain / no dry land / high altitude fade (model, not Arma runtime)')