
import numpy as np
from scipy.stats import poisson


WEIGHTS = {
    "last5": 0.50,
    "last10": 0.25,
    "season": 0.25,
}

MARKET_THRESHOLD = 0.80


def weighted_rate(last5, last10, season):
    values = [last5, last10, season]

    if any(not np.isfinite(x) or x < 0 for x in values):
        raise ValueError("Statistics must be finite and non-negative.")

    return (
        WEIGHTS["last5"] * last5
        + WEIGHTS["last10"] * last10
        + WEIGHTS["season"] * season
    )


def calculate_expected_goals(
    home_stats,
    away_stats,
    league_home_avg,
    league_away_avg,
):
    if league_home_avg <= 0 or league_away_avg <= 0:
        raise ValueError("League averages must be positive.")

    home_attack = weighted_rate(
        home_stats["last5_scored"],
        home_stats["last10_scored"],
        home_stats["season_scored"],
    )

    away_attack = weighted_rate(
        away_stats["last5_scored"],
        away_stats["last10_scored"],
        away_stats["season_scored"],
    )

    home_defence = weighted_rate(
        home_stats["last5_conceded"],
        home_stats["last10_conceded"],
        home_stats["season_conceded"],
    )

    away_defence = weighted_rate(
        away_stats["last5_conceded"],
        away_stats["last10_conceded"],
        away_stats["season_conceded"],
    )

    lambda_home = (
        league_home_avg
        * (home_attack / league_home_avg)
        * (away_defence / league_home_avg)
    )

    lambda_away = (
        league_away_avg
        * (away_attack / league_away_avg)
        * (home_defence / league_away_avg)
    )

    return max(lambda_home, 0), max(lambda_away, 0)


def calculate_markets(lambda_home, lambda_away):
    total_lambda = lambda_home + lambda_away

    over_05 = poisson.sf(0, total_lambda)
    over_15 = poisson.sf(1, total_lambda)
    over_25 = poisson.sf(2, total_lambda)
    over_35 = poisson.sf(3, total_lambda)

    under_05 = poisson.cdf(0, total_lambda)
    under_15 = poisson.cdf(1, total_lambda)
    under_25 = poisson.cdf(2, total_lambda)
    under_35 = poisson.cdf(3, total_lambda)

    btts_yes = (
        (1 - np.exp(-lambda_home))
        * (1 - np.exp(-lambda_away))
    )

    btts_no = 1 - btts_yes

    return {
        "over_0.5": float(over_05),
        "over_1.5": float(over_15),
        "over_2.5": float(over_25),
        "over_3.5": float(over_35),
        "under_0.5": float(under_05),
        "under_1.5": float(under_15),
        "under_2.5": float(under_25),
        "under_3.5": float(under_35),
        "btts_yes": float(btts_yes),
        "btts_no": float(btts_no),
    }


def top_scorelines(lambda_home, lambda_away, count=5):
    goals = np.arange(12)

    home_probs = poisson.pmf(goals, lambda_home)
    away_probs = poisson.pmf(goals, lambda_away)

    matrix = np.outer(home_probs, away_probs)

    results = []

    for home_goals in range(12):
        for away_goals in range(12):
            results.append({
                "score": f"{home_goals}-{away_goals}",
                "probability": float(
                    matrix[home_goals, away_goals]
                ),
            })

    return sorted(
        results,
        key=lambda item: item["probability"],
        reverse=True,
    )[:count]


def predict_match(
    home_stats,
    away_stats,
    league_home_avg=1.45,
    league_away_avg=1.15,
):
    lambda_home, lambda_away = calculate_expected_goals(
        home_stats,
        away_stats,
        league_home_avg,
        league_away_avg,
    )

    markets = calculate_markets(lambda_home, lambda_away)

    qualifying = {
        market: probability
        for market, probability in markets.items()
        if probability >= MARKET_THRESHOLD
    }

    return {
        "expected_home_goals": round(lambda_home, 3),
        "expected_away_goals": round(lambda_away, 3),
        "markets": markets,
        "qualifying_markets": qualifying,
        "top_scorelines": top_scorelines(
            lambda_home,
            lambda_away,
        ),
    }
