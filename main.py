"""Undervisited Radar — spot the next small game about to break out.

For every snapshot file in the input directory this program ranks the
games that are still under 25,000 total visits by how likely they look
to reach 100,000 visits during the 30 days after the snapshot, and
writes the best ten ids (most likely first) to the matching output
file as {"ranked": [...]}.

The forecast for a game combines four signals read off its record:

* where its daily traffic already is (mean of the last three days),
* how fast that traffic is climbing (a least-squares fit on the log of
  the daily counts, so steady multiplicative growth scores well and a
  single spiky day does not dominate),
* how sticky the game is (favorites per visit and average session
  length — growth in a game players love tends to keep going), and
* how long it has been out (an old game that is still tiny has usually
  already had its chance).

One extra decision happens before any ranking: some weeks nothing
breaks out at all, and on those weeks any non-empty answer scores
zero. The tell is the established games (25,000 visits and up): when
their combined traffic over the last three days of the window sags
far below the first three days, the whole platform is cooling and the
program answers with an empty list. On the twelve practice snapshots
that ratio sits between 0.85 and 0.88 for the no-breakout weeks and at
0.98 or higher for every week with breakouts, so the cut is placed at
0.93, comfortably inside the gap.

Python 3.13, standard library only. No network, no randomness, no
clock reads: the same snapshot always produces the same bytes.
"""

import json
import math
import os
import sys

# The grader mounts the case at /input and collects answers from
# /output; the environment overrides exist only so the program can be
# exercised against local folders while developing.
IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

VISIT_CAP = 25000        # games at or above this many visits are ineligible
SHORTLIST = 10           # the answer holds at most ten ids
COOLING_CUT = 0.93       # established-game drift below this => empty answer


def fit_log_growth(daily):
    """Daily growth rate: slope of log(daily visits) against day index.

    Only days with at least one visit take part — a game that launched
    mid-window has leading zeros that are not data. Fewer than three
    usable days cannot support a slope, so they report no growth.
    """
    pts = [(day, v) for day, v in enumerate(daily) if v > 0]
    if len(pts) < 3:
        return 0.0
    n = float(len(pts))
    mean_x = sum(p[0] for p in pts) / n
    mean_y = sum(math.log(p[1]) for p in pts) / n
    cov = sum((p[0] - mean_x) * (math.log(p[1]) - mean_y) for p in pts)
    var = sum((p[0] - mean_x) ** 2 for p in pts)
    if var <= 0.0:
        return 0.0
    return cov / var


def forecast_score(game):
    """One number per game: bigger means a breakout looks likelier."""
    daily = list(game.get("daily_visits") or [0])
    recent_level = sum(daily[-3:]) / 3.0

    growth = fit_log_growth(daily)
    active_days = sum(1 for v in daily if v > 0)
    if active_days < 6:
        # A brand-new launch offers only a handful of points, so its
        # fitted slope is mostly luck; trust it only a third as much
        # and let the level and stickiness carry the judgement.
        growth *= 0.3

    # Guard the division below: a record with zero visits still gets a
    # (very low) score from its daily counts instead of crashing.
    visits = max(int(game.get("visits", 0)), 1)
    fav_share = game.get("favorites", 0) / visits
    session = float(game.get("avg_session_min", 0))
    # Stickiness, centred so a typical game (about 5% favorites, about
    # 14-minute sessions) contributes roughly zero.
    stickiness = (fav_share - 0.05) * 8.0 + (session - 14.0) / 14.0

    age_days = int(game.get("days_since_release", 1))
    return (
        math.log(max(recent_level, 1.0))
        + 16.0 * growth
        + 1.5 * stickiness
        - 0.04 * age_days
    )


def established_drift(games):
    """Last-3-days vs first-3-days traffic for the big games.

    Established titles are the platform's thermometer: their traffic
    cannot be a breakout story, so a fall in it reflects the week
    itself rather than any one game.
    """
    big = [g for g in games if int(g.get("visits", 0)) >= VISIT_CAP]
    pool = big if big else list(games)
    head = 0
    tail = 0
    for g in pool:
        daily = g.get("daily_visits") or []
        head += sum(daily[:3])
        tail += sum(daily[-3:])
    if head <= 0:
        return 1.0
    return tail / head


def choose_picks(snapshot):
    """The ranked shortlist for one snapshot (possibly empty)."""
    games = snapshot.get("games") or []
    if established_drift(games) < COOLING_CUT:
        return []
    ranked = []
    for g in games:
        if int(g.get("visits", 0)) >= VISIT_CAP:
            continue
        ranked.append((forecast_score(g), str(g.get("id"))))
    # Highest score first; the id tie-break keeps the ordering total,
    # which is what makes repeated runs byte-identical.
    ranked.sort(key=lambda pair: (-pair[0], pair[1]))
    return [gid for _score, gid in ranked[:SHORTLIST]]


def run():
    try:
        entries = sorted(os.listdir(IN_DIR))
    except Exception:
        return 0
    for entry in entries:
        if not entry.endswith(".in"):
            continue
        stem = entry[:-len(".in")]
        try:
            with open(os.path.join(IN_DIR, entry), encoding="utf-8") as fh:
                snapshot = json.load(fh)
            picks = choose_picks(snapshot)
        except Exception:
            picks = []
        text = json.dumps({"ranked": picks}) + "\n"
        try:
            os.makedirs(OUT_DIR, exist_ok=True)
        except Exception:
            pass
        try:
            target = os.path.join(OUT_DIR, stem + ".out")
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(text)
        except Exception:
            # A failed write loses that case at worst; the run itself
            # must still exit cleanly.
            pass
    return 0


if __name__ == "__main__":
    sys.exit(run())
