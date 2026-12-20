"""Графики по итогам моделирования стратегий (constant / martingale / reverse_martingale).

Запуск:
    python plot_strategies.py                       # файлы лежат рядом со скриптом
    python plot_strategies.py a.npz b.npz c.npz     # или передать пути явно
Результат: strategies.png (+ окно с графиками).
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
BASE = Path(__file__).resolve().parent  # папка, где лежит скрипт (simulation_data)
FILES = sys.argv[1:] or [
    BASE / "constant.npz",
    BASE / "martingale.npz",
    BASE / "reverse_martingale.npz",
]
COLORS = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple"]
N_PATHS = 30  # сколько случайных траекторий рисовать на каждой стратегии

# ---------- загрузка ----------
runs = {}
for path in FILES:
    d = np.load(path)
    name = str(d["strategy"])
    runs[name] = {
        "hist": d["capital_history"],    # (сессии, спины+1), после конца сессии держится последнее значение
        "final": d["final_capital"],
        "n_bets": d["n_bets"],
        "ruin_time": d["ruin_time"],     # -1 если разорения не было
        "init": int(d["initial_capital"]),
        "spins": int(d["max_spins"]),
    }

names = list(runs)
colors = dict(zip(names, COLORS))
init = runs[names[0]]["init"]
x = np.arange(runs[names[0]]["spins"] + 1)
rng = np.random.default_rng(0)

fig, ax = plt.subplots(2, 3, figsize=(18, 10))
fig.suptitle(f"Сравнение стратегий: {runs[names[0]]['hist'].shape[0]:,} сессий, "
             f"старт {init}", fontsize=14)

# ---------- 1. средний и медианный капитал ----------
a = ax[0, 0]
for n, r in runs.items():
    a.plot(x, r["hist"].mean(axis=0), color=colors[n], label=f"{n} (среднее)")
    a.plot(x, np.median(r["hist"], axis=0), color=colors[n], ls="--", alpha=0.7,
           label=f"{n} (медиана)")
a.axhline(init, color="gray", lw=0.8)
a.set(title="Средний и медианный капитал", xlabel="спин", ylabel="капитал")
a.legend(fontsize=8)

# ---------- 2. коридор 5-95% ----------
a = ax[0, 1]
for n, r in runs.items():
    lo, hi = np.percentile(r["hist"], [5, 95], axis=0)
    a.fill_between(x, lo, hi, color=colors[n], alpha=0.2)
    a.plot(x, np.percentile(r["hist"], 50, axis=0), color=colors[n], label=n)
a.axhline(init, color="gray", lw=0.8)
a.set(title="Медиана и коридор 5–95% перцентилей", xlabel="спин", ylabel="капитал")
a.legend()

# ---------- 3. накопленная вероятность разорения ----------
a = ax[0, 2]
for n, r in runs.items():
    rt = r["ruin_time"]
    rt = rt[rt >= 0]
    cum = np.cumsum(np.bincount(rt, minlength=len(x))[: len(x)]) / len(r["final"])
    a.plot(x, cum * 100, color=colors[n], label=n)
a.set(title="Накопленная вероятность разорения", xlabel="спин", ylabel="% сессий")
a.legend()

# ---------- 4. гистограммы финального капитала ----------
a = ax[1, 0]
hi_edge = max(np.percentile(r["final"], 99.5) for r in runs.values())
bins = np.linspace(0, hi_edge, 80)
for n, r in runs.items():
    a.hist(r["final"], bins=bins, histtype="step", lw=1.8, color=colors[n],
           density=True, label=n)
a.axvline(init, color="gray", lw=0.8)
a.set(title="Распределение финального капитала", xlabel="капитал", ylabel="плотность")
a.set_yscale("log")
a.legend()

# ---------- 5. примеры траекторий ----------
a = ax[1, 1]
for n, r in runs.items():
    idx = rng.choice(len(r["hist"]), N_PATHS, replace=False)
    for i in idx:
        a.plot(x, r["hist"][i], color=colors[n], alpha=0.25, lw=0.7)
    a.plot([], [], color=colors[n], label=n)
a.axhline(init, color="gray", lw=0.8)
a.set(title=f"Случайные траектории ({N_PATHS} на стратегию)", xlabel="спин", ylabel="капитал")
a.legend()

# ---------- 6. итоговые показатели ----------
a = ax[1, 2]
metrics = {
    "P(профит), %": lambda r: (r["final"] > r["init"]).mean() * 100,
    "P(убыток), %": lambda r: (r["final"] < r["init"]).mean() * 100,
    "P(разорение), %": lambda r: (r["final"] == 0).mean() * 100,
}
w = 0.8 / len(names)
for j, n in enumerate(names):
    vals = [f(runs[n]) for f in metrics.values()]
    bars = a.bar(np.arange(len(metrics)) + j * w, vals, w, color=colors[n], label=n)
    a.bar_label(bars, fmt="%.1f", fontsize=8)
a.set_xticks(np.arange(len(metrics)) + w * (len(names) - 1) / 2, list(metrics))
a.set(title="Исходы сессий", ylabel="%")
a.legend()

plt.tight_layout()
plt.savefig("strategies.png", dpi=130)

# ---------- краткая сводка в консоль ----------
print(f"{'стратегия':<20}{'ср. финал':>11}{'медиана':>10}{'P(профит)':>11}{'P(разор.)':>11}"
      f"{'ср. ставок':>12}")
for n, r in runs.items():
    print(f"{n:<20}{r['final'].mean():>11.0f}{np.median(r['final']):>10.0f}"
          f"{(r['final'] > r['init']).mean():>11.1%}{(r['final'] == 0).mean():>11.1%}"
          f"{r['n_bets'].mean():>12.1f}")
plt.show()
