import random
from pathlib import Path
import numpy as np
from config import (INITIAL_CAPITAL, INITIAL_BET, MAX_BET, MAX_SPINS, N_SIMULATIONS, SEED)
from roulette import spin
from strategies import STRATEGIES, next_bet

def simulate_session(strategy,
                     rng,
                     initial_capital=INITIAL_CAPITAL,
                     initial_bet=INITIAL_BET,
                     max_bet=MAX_BET,
                     max_spins=MAX_SPINS,
                     outcomes=None):

    capital = initial_capital
    bet = initial_bet
    history = [capital]

    for i in range(max_spins):
        # Проверяем, хватает ли денег на ставку
        if capital < bet:
            break

        # Получаем результат вращения
        if outcomes is None:
            won = spin(rng)
        else:
            won = outcomes[i]

        # Изменяем капитал
        if won:
            capital += bet
        else:
            capital -= bet

        # Сохраняем капитал
        history.append(capital)

        # Рассчитываем следующую ставку
        bet = next_bet(
            strategy, bet, won,
            initial_bet, max_bet
        )

    # Количество совершенных ставок
    n_bets = len(history) - 1
    ruin_time = -1

    # Определяем причину завершения игры
    if capital == 0:
        stop_reason = "ruin"
        ruin_time = n_bets

    elif n_bets == max_spins:
        stop_reason = "horizon"

    else:
        stop_reason = "insufficient"

    # После остановки капитал больше не меняется
    while len(history) < max_spins + 1:
        history.append(capital)

    return {
        "capital_history": history,
        "final_capital": capital,
        "n_bets": n_bets,
        "stop_reason": stop_reason,
        "ruin_time": ruin_time
    }


def simulate(strategy,
             initial_capital=INITIAL_CAPITAL,
             initial_bet=INITIAL_BET,
             max_bet=MAX_BET,
             max_spins=MAX_SPINS,
             n_sessions=N_SIMULATIONS,
             seed=SEED):

    if strategy not in STRATEGIES:
        raise ValueError("Неизвестная стратегия")

    if initial_capital < 0 or not 0 < initial_bet <= max_bet:
        raise ValueError("Некорректный капитал или ставка")

    if max_spins < 1 or n_sessions < 1:
        raise ValueError("Некорректное число вращений или сессий")

    rng = random.Random(seed)

    # Массивы для хранения результатов
    results = {
        "capital_history": np.empty(
            (n_sessions, max_spins + 1), dtype=np.int64
        ),
        "final_capital": np.empty(n_sessions, dtype=np.int64),
        "n_bets": np.empty(n_sessions, dtype=np.int64),
        "stop_reason": np.empty(n_sessions, dtype="U12"),
        "ruin_time": np.empty(n_sessions, dtype=np.int64)
    }

    # Запускаем метод Монте-Карло
    for i in range(n_sessions):
        session = simulate_session(
            strategy, rng, initial_capital,
            initial_bet, max_bet, max_spins
        )

        # Сохраняем результаты одной сессии
        for name in results:
            results[name][i] = session[name]

    # Добавляем параметры эксперимента
    results.update({
        "strategy": strategy,
        "initial_capital": initial_capital,
        "initial_bet": initial_bet,
        "max_bet": max_bet,
        "max_spins": max_spins,
        "n_sessions": n_sessions,
        "seed": seed
    })
    return results

if __name__ == "__main__":
    folder = Path("simulation_data")
    folder.mkdir(exist_ok=True)

    for strategy in STRATEGIES:
        results = simulate(strategy)
        np.savez_compressed(
            folder / f"{strategy}.npz",
            **results
        )
        print(f"{strategy}: моделирование завершено")

        del results
