[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fawulana/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-entry/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/Fawulana/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4-entry/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar: Rank the Next Roblox Breakout

An offline forecaster for make.fun's
`u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4` bounty. It
reads one snapshot of game records from `/input/<id>.in` and writes a
ranked shortlist of at most 10 game ids — only games under 25,000 total
visits — to `/output/<id>.out` as `{"ranked": [...]}`, likeliest to pass
100,000 visits within the next 30 days first.

## How it ranks

Each eligible game is scored from its snapshot record:

- **Recent level** — the mean of its last 3 daily visit counts (log scale).
- **Growth** — the least-squares slope of log daily visits over the days
  it recorded any visits; for launches with fewer than 6 active days the
  slope is damped, since a few days of history make it mostly noise.
- **Age discount** — older games that are still small rarely take off, so
  each day since release subtracts a little.
- **Staying power** — favorite share (favorites / visits) and average
  session length, centred on typical values, stand in for how long a
  game's growth is likely to last.

The program also decides whether the week looks like one where nothing
breaks out: when the established games' (25,000+ visits) daily traffic
over the last 3 days of the window has drifted well below the first 3
days, it answers with an empty list instead. On the 12 practice
snapshots that rule separates the three no-breakout weeks (drift
0.85–0.88) from every breakout week (0.98+), and the ranker scores
0.07–0.86 per breakout week (best on viral weeks).

## The program

`main.py` (Python 3.13, standard library only) runs offline with no
network, no randomness and no timestamps, so two runs write
byte-identical output. It creates `/output` if needed, tolerates a
read-only working directory, and exits 0 even if a write fails.

Run it locally with:

```sh
mkdir -p in out
cp snapshot.in in/case1.in
MAKEFUN_INPUT_DIR=in MAKEFUN_OUTPUT_DIR=out python3 main.py
cat out/case1.out
```

## Files

- `main.py` — the entrypoint; reads `/input`, ranks, writes `/output`.
- `LICENSE` — MIT.
