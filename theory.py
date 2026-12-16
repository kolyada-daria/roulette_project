"""Теория независимых испытаний и случайного блуждания."""
from math import comb

def moments(n, p, start, step):
    return start + n*step*(2*p-1), 4*n*step**2*p*(1-p)

def binomial(n, k, p):
    return comb(n,k)*p**k*(1-p)**(n-k) if 0 <= k <= n else 0.0

def first_hit(a, t, p):
    if t < a or (t-a)%2 or t == 0:
        return 0.0
    return a/t*binomial(t,(t-a)//2,p)

def reflection(a, n, p):
    return 1.0 if a == 0 else sum(first_hit(a,t,p) for t in range(1,n+1))

def recurrence(a, n, p):
    import numpy as np
    v = np.zeros(a+n+2); v[0] = 1
    for _ in range(n):
        w = v.copy(); w[1:-1] = p*v[2:] + (1-p)*v[:-2]; v = w
    return float(v[a])
