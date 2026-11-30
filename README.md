# The World Today — Sunday 29 November 2026

One image summing up the world news of Sunday 29 November 2026, rendered
as a newspaper front page: a Spain election lead, nine illustrated cards,
a world map with numbered dots, a 36-item "Also on Sunday" list, a UTC
timeline, and a DATE CHECK strip naming what is *not* Sunday news.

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
  (1 lead + 9 cards + 36 also), 11 regions, 21 fields, every story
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
