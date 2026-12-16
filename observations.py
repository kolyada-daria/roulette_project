"""Описательная статистика объединённой архивной выборки, без ранжирования моделей."""
from pathlib import Path
import argparse
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def analyze(paths, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=True)
    samples = []; durations = []; checks = []
    for path in paths:
        with np.load(path, allow_pickle=False) as data:
            h = data['capital_history']; x = data['final_capital']; n = data['n_bets']; t = data['ruin_time']; s = data['stop_reason']
            assert h.shape == (len(x), int(data['max_spins']) + 1)
            assert np.array_equal(h[:, -1], x)
            assert np.all(h >= 0) and np.all((n >= 0) & (n < h.shape[1]))
            assert np.array_equal(s == 'ruin', x == 0)
            assert np.array_equal(t >= 0, s == 'ruin')
            assert np.all(t[t >= 0] == n[t >= 0])
            assert np.all(np.isin(s, ['ruin','insufficient','horizon']))
            for i in range(len(x)):
                assert np.all(h[i, n[i]:] == x[i])
            checks.append({'file': Path(path).name, 'rows': len(x), 'checks_passed': True})
            samples.append(x.copy()); durations.append(n.copy())
    x = np.concatenate(samples); n = np.concatenate(durations)
    result = {'n': len(x), 'mean': float(x.mean()), 'median': float(np.median(x)), 'variance': float(x.var(ddof=1)), 'std': float(x.std(ddof=1)), 'quartiles': np.quantile(x,[.25,.5,.75]).tolist(), 'mean_duration': float(n.mean()), 'checks': checks}
    (output/'observations.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    fig, ax = plt.subplots(figsize=(8,4)); ax.hist(x,bins=60); ax.set(xlabel='Итоговое значение, усл. ед.',ylabel='Число наблюдений',title='Объединённая архивная выборка'); fig.tight_layout(); fig.savefig(output/'pooled_hist.png',dpi=180); plt.close(fig)
    return result

if __name__ == '__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('paths',nargs='+'); parser.add_argument('--output',default='results_archive'); args=parser.parse_args(); print(analyze(args.paths,args.output))
