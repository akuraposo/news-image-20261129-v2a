[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/akuraposo/news-image-20261129-v2a/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/akuraposo/news-image-20261129-v2a/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

# The World in One Day — 29 November 2026 (variant A: broadsheet maximalist)

A make.fun entry for **news-image-20261129**: "Sum up 29 November's world
news in one image" ($100, free entry).

`main.py` (Python 3.13 standard library only, no network at runtime) draws
a dense broadsheet front page — masthead naming the day, the lead story
(Spain turns right: PP 132, Vox 52, right bloc 184 of 350), a by-the-numbers
strip, a 3×2 grid of story cards, and a three-column briefs section — and
writes one deterministic 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`.

- **46 dated stories** (lead 3, cards 27, briefs 16), all dated 29 Nov 2026
- **13 regions**: Spain, Middle East, Ukraine, Asia, Americas, Markets,
  World, Europe, Britain, Africa, Sport, Tech, Culture
- **16 code-drawn scenes**: parliament seat bars, tanker + naval mine,
  dove, ballot box, talks table, quake, market chart, plus card icons and
  brief-group pictograms
- Claims are labelled as claims; no hype, no speculation shown as fact
- Headlines 30–42px at 1024px so the page stays legible at 510px wide

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical output. Output is a valid PNG ≤ 1 MiB.
