"""Абстрактное блуждание в целочисленных единицах, без игровых правил."""
import numpy as np

def walk(n=200, size=100000, a=100, p=18/37, seed=42):
    rng=np.random.default_rng(seed)
    x=np.full(size,a); free=x.copy(); hit=np.full(size,-1); means=[float(a)]; paths=[x[:8].copy()]; wins=np.zeros(size,dtype=int)
    for t in range(1,n+1):
        up=rng.random(size)<p; delta=2*up.astype(int)-1
        wins+=up; free+=delta
        x+=delta*(x>0); hit[(x==0)&(hit<0)]=t
        means.append(float(x.mean())); paths.append(x[:8].copy())
    return dict(final=x, free=free, hit=hit, means=np.array(means), paths=np.array(paths), wins=wins)
