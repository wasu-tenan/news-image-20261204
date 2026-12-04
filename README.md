# The World — Friday 4 December 2026, in one image

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?ref=2mmz0hmg)
[![Rank](https://make.fun/badge/news-image-20261204/wasu-tenan/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![Reward](https://make.fun/badge/news-image-20261204/wasu-tenan/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A cream broadsheet front page that sums up the world's news of
**Friday 4 December 2026**: 35 verified stories from 6 regions, a world
map with 12 stories pinned, a KPI strip and a date-check box — drawn
deterministically by `main.py` (Python 3 standard library only, no
network, no Pillow).

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024, under 1 MiB, byte-identical every run
```

## Contents

- `main.py` — the whole entry: 5x7 bitmap font, canvas, PNG encoder,
  story data, world map and broadsheet layout.
- `LICENSE` — MIT.

Every story carries a region badge and a source tag. Stories were verified
against the day's wires on 4 December 2026; two Friday developments
(Trump's 63 pardons and commutations; the Nepal flood toll of 5,366)
were swapped in after re-checking.
