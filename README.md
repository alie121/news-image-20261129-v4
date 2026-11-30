# news-image-20261129-v4

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/alie121/news-image-20261129-v4/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/alie121/news-image-20261129-v4/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

The World Today — one image summing up the world news of Sunday 29 November 2026, rendered as a newspaper front page: a Spain election lead, nine illustrated cards, a world map with numbered dots, a 36-item "Also on Sunday" list, a UTC timeline, and a DATE CHECK strip naming what is *not* Sunday news.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=0p8fnd32&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>

## How it is built

- `render.py` (local, Pillow + DejaVu) draws `entry.png` (1024×1024) from
  `data/stories.json` and writes `preview_300.png` / `preview_512.png`
  for the 300-pixel legibility check. Run it with:
  `python3 render.py`
- `main.py` is the sandbox entrypoint (Python 3.13, stdlib only, no
  network). It only copies the pre-rendered `entry.png` to
  `/output/entry.png`, so two runs write byte-identical output.
- `fonts/` holds DejaVu Serif / Sans (free licence, see
  `fonts/LICENSE-DejaVu.txt`). No other external assets.
- `data/stories.json` is the single source of truth: 46 stories
  (1 lead + 9 cards + 36 also), 11 regions, 20 fields, every story
  dated 29 November 2026 with its tag (OFFICIAL / CONFIRMED / CLAIM /
  REPORTED) and source. Stories that are *not* 29 November are listed
  in the DATE CHECK strip, never as news.

## Verification

- `python3 render.py` prints story/region/field counts, the headline
  size, the last ink row (must be ≤ 1010), and the PNG size (≤ 1 MiB).
  It asserts that no headline wraps past its allotted lines.
- `python3 main.py` twice from empty output folders, then compare the
  SHA-256 of `/output/entry.png` — the two runs must be identical, and
  identical to `entry.png` in this repo.
- Open `preview_300.png`: the date headline, the lead headline, at
  least 6 of 9 card headlines, and the tag colours must still read.

## Licence

MIT (see `LICENSE`). DejaVu fonts are under the Bitstream Vera licence
with DejaVu changes in the public domain (see `fonts/LICENSE-DejaVu.txt`).
