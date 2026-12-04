[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fawulana/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fawulana/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

An offline forecaster built for make.fun's
`u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4` bounty.
For each snapshot in `/input/<id>.in` it writes a ranked shortlist of
at most 10 game ids to `/output/<id>.out` as `{"ranked": [...]}` —
only games under 25,000 total visits, ordered by how likely each one
looks to pass 100,000 visits within the 30 days after the snapshot.

## How a game is scored

Four signals are combined into a single forecast score:

- **Recent level.** The mean of the last 3 daily visit counts, on a
  log scale — a game already pulling thousands of visits a day needs
  far less growth to reach 100k than one pulling dozens.
- **Growth.** The least-squares slope of log daily visits over the
  days the game recorded any visits. Log-linear growth separates
  steady climbers from one-day spikes. For launches with fewer than 6
  active days the slope is damped to a third, because a slope fitted
  to a handful of days is mostly noise.
- **Stickiness.** Favorites per visit and average session length,
  centred on typical values (about 5% and 14 minutes). The rules say
  staying power shows in exactly these two fields, so they tilt the
  score toward games whose growth is likely to persist.
- **Age.** A small penalty per day since release: a game that has been
  out for months and is still tiny has usually already had its chance.

## The empty-list decision

Some weeks nothing breaks out, and then any pick scores zero while an
empty list scores full marks. The program detects those weeks from
the established games (25,000+ visits): if their combined traffic in
the last 3 days of the window has fallen well below the first 3 days
(drift under 0.93), the platform is cooling and the answer is an
empty list. On the 12 practice snapshots the no-breakout weeks sit at
drift 0.85–0.88 and every breakout week at 0.98 or above, so the cut
sits inside a wide, clean gap.

## Running it

`main.py` is Python 3.13, standard library only, fully offline and
deterministic — no randomness, no clock — so two runs over the same
snapshot write identical bytes. It creates `/output` when needed,
tolerates a read-only working directory, and exits 0 even if a write
fails.

```sh
mkdir -p in out
cp snapshot.in in/case1.in
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/case1.out
```

(The `MAKEFUN_*_DIR` overrides exist for local testing; the grader
uses the default `/input` and `/output`.)

## Files

- `main.py` — the entrypoint: reads snapshots, ranks, writes answers.
- `LICENSE` — MIT.
