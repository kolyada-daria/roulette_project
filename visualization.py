from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from theory import binomial

def plots(data, n, p, a, folder='plots'):
    folder=Path(folder); folder.mkdir(exist_ok=True)
    def save(name, title, xlabel, ylabel):
        plt.title(title); plt.xlabel(xlabel); plt.ylabel(ylabel); plt.tight_layout(); plt.savefig(folder/(name+'.png'),dpi=160); plt.close()
    plt.plot(data['paths']); save('paths','Траектории случайного блуждания','Шаг','Состояние')
    plt.plot(data['means'],label='Эксперимент'); plt.plot(a+np.arange(n+1)*(2*p-1),'--',label='Теория без остановки'); plt.legend(); save('mean','Среднее состояние','Шаг','Среднее')
    plt.hist(data['free'],bins=40); save('hist','Распределение конечного состояния','Состояние','Частота')
    k=np.arange(n+1); plt.plot(k,[binomial(n,int(i),p) for i in k],label='Теория'); plt.plot(k,np.bincount(data['wins'],minlength=n+1)/len(data['wins']),label='Эксперимент'); plt.legend(); save('binomial','Биномиальное распределение','Число положительных исходов','Вероятность')
    x=data['free']; plt.plot(np.cumsum(x)/np.arange(1,len(x)+1)); plt.axhline(a+n*(2*p-1),linestyle='--'); plt.xscale('log'); save('convergence','Сходимость среднего','Объём выборки','Среднее')
