import json
from pathlib import Path
from analysis import describe, wilson
from theory import moments, reflection, recurrence
from experiments import walk
from visualization import plots

def main():
    n,p,a=200,18/37,100
    data=walk(n=n,p=p,a=a); m,v=moments(n,p,a,1)
    k=int((data['hit']>=0).sum()); size=len(data['hit'])
    result=dict(n=n,size=size, theory_mean=m,theory_variance=v, sample=describe(data['free']), hits=k, interval=wilson(k,size), reflection=reflection(a,n,p), recurrence=recurrence(a,n,p))
    Path('results').mkdir(exist_ok=True); Path('results/summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8'); plots(data,n,p,a); print(json.dumps(result,indent=2))
if __name__=='__main__': main()
