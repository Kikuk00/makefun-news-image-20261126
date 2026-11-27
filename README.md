[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/Kikuk00/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/Kikuk00/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

# The World Today — Thursday, 26 November 2026

One image that sums up the world's news of Thursday 26 November 2026:
a newspaper front page with the day's six biggest stories, each in its
own panel with an illustration, a headline, and one short factual line.

`main.py` (Python 3.13, standard library only) copies the bundled
`entry.png` to the output directory. `entry.png` is drawn by a
pure-Python renderer (5x7 bitmap font, vector pictograms, hand-rolled
PNG encoder, standard library only) — no photographs, no copied
artwork, no garbled text. `gen.py` is the drawing script that produced
`entry.png`.

## The six stories

1. **US proposes new tariffs on 14 trading partners** — Washington
   proposes Section 301 duties on China, Japan, the EU and more;
   China faces 20%. Reported 25–26 Nov 2026 (Reuters/AP; Taiwan's
   government responded on 26 Nov).
2. **EU leaders meet on Ukraine funding** — Special European Council
   summit in Brussels, 26–27 Nov, decides Ukraine funding for 2027
   and the EU budget to 2034. Source: European Council / AP.
3. **India marks 26/11, 18 years on** — India remembers the 2008
   Mumbai attacks and marks Constitution Day (Samvidhan Divas) on
   26 November. Source: Observer Voice / SelfStudys 26 Nov roundups.
4. **North Korea expels Swiss envoy** — Pyongyang shuts
   Switzerland's newly opened Pyongyang office and orders its envoy
   out within 48 hours, over Swiss sanctions. Source: Reuters,
   25 Nov 2026.
5. **Gukesh draws game 2 in Geneva** — World champion D Gukesh
   draws with Javokhir Sindarov in game 2 of the World Chess
   Championship. Reported 26 Nov 2026.
6. **Andy Taylor dies at 65** — Duran Duran guitarist Andy Taylor
   dies at 65. Reported 26 Nov 2026 (The Hindu).

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png, byte-identical to entry.png
```
