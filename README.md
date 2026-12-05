# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kajeenonchalant/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kajeenonchalant/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

"The World in One Day" — a pure-stdlib Python program that draws its own one-page newspaper infographic for Friday, 4 December 2026: a hand-built rasteriser, a 5x7 bitmap font and a zlib PNG encoder render a bold 1024x1024 front page covering the day's lead stories (Gibran Rakabuming's resignation as Indonesia's vice president and the succession vote set for 11 December, a third straight day of Russian strikes on Kyiv, India's parliament passing the women's-reservation bills, the UAE quitting the Sudan Quad, a magnitude 5.5 earthquake in central Turkey, and the Sorong riots) with a news ticker along the bottom. Type is kept big and lines short — a scale-6 date, a scale-5 lead headline, scale-3 card headlines and body copy, and big stat numerals (20+, 5.5, 88) — so the page stays legible even when viewed at about 300px across. Two runs produce a byte-identical PNG.

## How it works

Everything is painted by hand into a single RGB pixel buffer — there is no image library anywhere in the pipeline:

1. **Canvas primitives** (`paint_rect`, `paint_frame`, `paint_disc`, `paint_line`) plot rectangles, outlines, discs and thick lines directly into the buffer, clipping at the page edges.
2. **A 5×7 bitmap font** (`GLYPHS`) renders all text. `paint_text` stamps one glyph cell at a time (with a shifted second stamp for bold), `split_lines` does greedy word wrapping, and `paint_paragraph` stacks the wrapped lines.
3. **Icons, stats and lead art** — an enlarged burst-and-drone for the Ukraine card, a domed assembly for India, a big "20+" numeral for the Sudan card and a big "5.5" for Turkey, and an enlarged Jakarta skyline with the Monas monument and a red-and-white flag for the lead story — are composed from the same primitives.
4. **Layout** (`build_page`) fills the navy masthead, the dominant lead panel, four tinted story cards (each with a solid colour header band), the Sorong strip with its red "88 ARRESTED" stat block, and the black ticker band at fixed coordinates on the 1024×1024 page.
5. **PNG encoding** (`encode_png`) serialises the buffer as filter-0 scanlines and wraps them in IHDR/IDAT/IEND chunks with `zlib` (level 9) and CRCs from the standard library.

Because the program reads nothing from the clock, the network or a random source, the output is fully deterministic: run it twice and the two `entry.png` files are byte-identical (SHA-256 `3bf2ec5b1abd9b9df16bb27b795fe378ac61bd1f0dbdfd88d48a62e32579ff0f`).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=w2n3ja7k&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
