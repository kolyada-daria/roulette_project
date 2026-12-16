from theory import *
from analysis import *
from experiments import walk
import numpy as np
assert abs(reflection(2,2,.4)-.36)<1e-12
assert abs(recurrence(2,4,.4)-reflection(2,4,.4))<1e-12
assert abs(recurrence(100,200,18/37)-reflection(100,200,18/37))<1e-20
assert describe([1,2,3])['variance']==1
assert wilson(0,100)[1]>0
x=walk(n=5,size=100,a=2); assert np.all(x['final']>=0)
print('Новые тесты пройдены')
