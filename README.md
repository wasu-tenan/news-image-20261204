# The World — Friday 4 December 2026, in one image

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?ref=2mmz0hmg)
[![rank](https://make.fun/badge/news-image-20261204/wasu-tenan/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204?ref=2mmz0hmg)
[![reward](https://make.fun/badge/news-image-20261204/wasu-tenan/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?ref=2mmz0hmg)

A magazine-front-page summary of Friday 4 December 2026, drawn entirely in
code. Entry for the [make.fun bounty "Sum up 4 December's world news in one
image"](https://make.fun/bounty/news-image-20261204?ref=2mmz0hmg).

## What the image shows

- **Masthead** — Friday 4 December 2026, with the day's three biggest stories.
- **Three hero panels** with original vector scenes: Kyiv's day of mourning,
  Kim Jong Un's train home from China, and chess Game 9 (Sindarov leads
  Gukesh 5–3).
- **Friday in numbers** — 13 Kyiv civilians mourned, India's repo rate at
  6.00%, the US jobs report due 13:30 UTC, 181,000 jobless claims, 70,000
  flyers hit by the Italy strike.
- **The day's 13 biggest stories** — each a card with a region badge, a
  status badge (CONFIRMED / OFFICIAL / CLAIM / TODAY) and a WHY IT MATTERS
  line, plus 13 more in the "Also on Friday" list.
- **The day in UTC** — a timeline of the day's timed events.
- **World map** with numbered pins 1–13 matching the featured stories.
- **Date check footer** — stories left out on purpose because they were not
  dated 4 December (Bitcoin's 14% plunge, the Darfur drone strike, and
  others, all 3 December or earlier).

Every story happened or was first reported on Friday 4 December 2026,
verified against Reuters, AP, AFP, BBC, RBI, KCNA and FIDE reporting of
that day.

## How it is built

`main.py` (Python 3.13, standard library only — no Pillow, no network)
draws the whole page with a hand-written stroke font and a small PNG
encoder, and writes a deterministic 1024×1024 PNG to
`$MAKEFUN_OUTPUT_DIR/entry.png`.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Three runs produce byte-identical output (63,100 bytes, under the 1 MiB
limit).

## License

MIT — see [LICENSE](LICENSE).
