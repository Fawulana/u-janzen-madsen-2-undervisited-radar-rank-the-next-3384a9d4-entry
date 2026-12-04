"""Undervisited Radar: rank the next Roblox breakout.

Reads one snapshot JSON from /input/<id>.in and writes a ranked shortlist
of at most 10 eligible game ids (visits < 25,000) to /output/<id>.out as
{"ranked": [...]}. The ranking projects each game's recent daily-visit
level and log-linear growth forward, discounted by age and adjusted by
staying power (favorite share and session length). When the established
games' traffic is drifting down hard, the week looks like one where
nothing breaks out and the program answers with an empty list.

Standard library only, fully offline, deterministic.
"""

import json
import math
import os
import sys

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

ELIGIBLE_MAX = 25000
MAX_PICKS = 10
# Established-game drift (recent 3 days vs first 3 days of the window)
# below this marks a no-breakout week: in the practice snapshots those
# weeks sit at 0.85-0.88 while every breakout week is at 0.98 or above.
EMPTY_DRIFT = 0.93


def log_slope(points):
    """Least-squares slope of log(value) over the given (index, value) points."""
    if len(points) < 3:
        return 0.0
    xs = [p[0] for p in points]
    ys = [math.log(p[1]) for p in points]
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    den = sum((x - mx) ** 2 for x in xs)
    if den <= 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def game_score(game):
    """Higher means likelier to pass 100,000 visits within 30 days."""
    daily = game.get("daily_visits") or [0]
    last3 = sum(daily[-3:]) / 3.0
    nonzero = [(i, v) for i, v in enumerate(daily) if v > 0]
    slope = log_slope(nonzero)
    if len(nonzero) < 6:
        # A launch with only a few days of history gives a slope that is
        # mostly noise; lean on its level and quality instead.
        slope *= 0.3
    visits = max(int(game.get("visits", 0)), 1)
    # Staying power: the share of visits that became favorites and the
    # average session length, both centred on typical values so an
    # average game contributes roughly nothing either way.
    fav_rate = game.get("favorites", 0) / visits
    quality = (fav_rate - 0.05) * 8.0 + (float(game.get("avg_session_min", 0)) - 14.0) / 14.0
    age = int(game.get("days_since_release", 1))
    return (
        math.log(max(last3, 1.0))
        + 16.0 * slope
        - 0.04 * age
        + 1.5 * quality
    )


def platform_drift(games):
    """Recent-vs-early daily traffic ratio for established games."""
    pool = [g for g in games if int(g.get("visits", 0)) >= ELIGIBLE_MAX]
    if not pool:
        pool = games
    early = 0
    recent = 0
    for g in pool:
        daily = g.get("daily_visits") or []
        early += sum(daily[:3])
        recent += sum(daily[-3:])
    if early <= 0:
        return 1.0
    return recent / early


def rank_games(snapshot):
    games = snapshot.get("games") or []
    if platform_drift(games) < EMPTY_DRIFT:
        return []
    scored = []
    for g in games:
        if int(g.get("visits", 0)) >= ELIGIBLE_MAX:
            continue
        scored.append((game_score(g), str(g.get("id"))))
    # Sort by score descending, then id ascending so ties are stable and
    # two runs over the same snapshot write identical bytes.
    scored.sort(key=lambda item: (-item[0], item[1]))
    return [gid for _, gid in scored[:MAX_PICKS]]


def main():
    try:
        names = sorted(os.listdir(INPUT_DIR))
    except Exception:
        return 0
    for name in names:
        if not name.endswith(".in"):
            continue
        case_id = name[:-3]
        try:
            with open(os.path.join(INPUT_DIR, name), "r", encoding="utf-8") as fh:
                snapshot = json.load(fh)
            ranked = rank_games(snapshot)
        except Exception:
            ranked = []
        payload = json.dumps({"ranked": ranked}) + "\n"
        try:
            os.makedirs(OUTPUT_DIR, exist_ok=True)
        except Exception:
            pass
        try:
            with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "w", encoding="utf-8") as fh:
                fh.write(payload)
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
