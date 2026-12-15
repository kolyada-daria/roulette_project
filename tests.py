import random
import numpy as np
from simulation import simulate_session, simulate
from strategies import STRATEGIES, next_bet


def play(strategy, outcomes, capital=1000, max_bet=5000):
    return simulate_session(
        strategy,
        random.Random(42),
        initial_capital=capital,
        max_bet=max_bet,
        max_spins=len(outcomes),
        outcomes=outcomes
    )


def run_tests():

    # Постоянная ставка
    r = play("constant", [True, False, True])
    assert r["capital_history"] == [1000, 1100, 1000, 1100]
    assert r["stop_reason"] == "horizon"

    # Мартингейл
    r = play("martingale", [False, False, True, True])
    assert r["capital_history"] == [1000, 900, 700, 1100, 1200]

    # Обратный Мартингейл
    r = play("reverse_martingale", [True, True, False, True])
    assert r["capital_history"] == [1000, 1100, 1300, 900, 1000]

    # Ограничение максимальной ставки
    assert next_bet("martingale", 3200, False, 100, 5000) == 5000
    r = play("martingale", [False, False, False, True], 550, 250)
    assert r["capital_history"] == [550, 450, 250, 0, 0]

    # Разорение
    r = play("constant", [False, False, True], capital=200)
    assert r["final_capital"] == 0
    assert r["stop_reason"] == "ruin"
    assert r["n_bets"] == 2
    assert r["ruin_time"] == 2
    assert r["capital_history"] == [200, 100, 0, 0]

    # Недостаточно денег для следующей ставки
    r = play("martingale", [False, False, True], capital=500)
    assert r["final_capital"] == 200
    assert r["stop_reason"] == "insufficient"
    assert r["n_bets"] == 2
    assert r["ruin_time"] == -1
    assert r["capital_history"] == [500, 400, 200, 200]

    # Остановка на последнем вращении
    r = play("constant", [False], capital=100)
    assert r["stop_reason"] == "ruin"
    r = play("martingale", [False], capital=250)
    assert r["stop_reason"] == "horizon"

    # Воспроизводимость и отсутствие отрицательного капитала
    for strategy in STRATEGIES:

        a = simulate(
            strategy,
            n_sessions=100,
            max_spins=50,
            initial_capital=1000
        )

        b = simulate(
            strategy,
            n_sessions=100,
            max_spins=50,
            initial_capital=1000
        )

        assert np.array_equal(
            a["capital_history"],
            b["capital_history"]
        )

        assert np.all(a["capital_history"] >= 0)

        assert np.array_equal(
            a["final_capital"],
            a["capital_history"][:, -1]
        )

    print("Все тесты пройдены")


if __name__ == "__main__":
    run_tests()
