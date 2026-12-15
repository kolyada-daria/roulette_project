STRATEGIES = [
    "constant",
    "martingale",
    "reverse_martingale"
]

def next_bet(strategy, bet, won, initial_bet, max_bet):
    if strategy == "constant":
        bet = initial_bet

    elif strategy == "martingale":
        if won:
            bet = initial_bet
        else:
            bet *= 2

    elif strategy == "reverse_martingale":
        if won:
            bet *= 2
        else:
            bet = initial_bet

    else:
        raise ValueError("Неизвестная стратегия")

    return min(bet, max_bet)
