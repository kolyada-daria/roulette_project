"""Общие статистические функции для числовых выборок."""
import numpy as np

def describe(values):
    x = np.asarray(values, dtype=float)
    if x.size < 2: raise ValueError('Нужно не менее двух наблюдений')
    return dict(mean=float(x.mean()), median=float(np.median(x)), variance=float(x.var(ddof=1)), std=float(x.std(ddof=1)), minimum=float(x.min()), maximum=float(x.max()), q1=float(np.quantile(x,.25)), q3=float(np.quantile(x,.75)))

def wilson(k, n):
    if not 0 <= k <= n or n <= 0: raise ValueError('Некорректная частота')
    z=1.95996398454; f=k/n; d=1+z*z/n
    c=(f+z*z/(2*n))/d; r=z*(f*(1-f)/n+z*z/(4*n*n))**.5/d
    return max(0,c-r), min(1,c+r)
