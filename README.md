# makefun-news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/kajeenonchalant/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/kajeenonchalant/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

"The World in One Day" — a pure-stdlib Python program that draws its own one-page newspaper infographic for Friday, 4 December 2026: a hand-built rasteriser, a 5x7 bitmap font and a zlib PNG encoder render a 1024x1024 front page covering the day's lead stories (Gibran Rakabuming's resignation as Indonesia's vice president and the succession vote set for 11 December, a third straight day of Russian strikes on Kyiv, India's parliament passing the women's-reservation bills, the UAE quitting the Sudan Quad, a magnitude 5.5 earthquake in central Turkey, and the Sorong riots) with a news ticker along the bottom. Two runs produce a byte-identical PNG.

## How it works

Everything is painted by hand into a single RGB pixel buffer — there is no image library anywhere in the pipeline:

1. **Canvas primitives** (`paint_rect`, `paint_frame`, `paint_disc`, `paint_line`) plot rectangles, outlines, discs and thick lines directly into the buffer, clipping at the page edges.
2. **A 5×7 bitmap font** (`GLYPHS`) renders all text. `paint_text` stamps one glyph cell at a time (with a shifted second stamp for bold), `split_lines` does greedy word wrapping, and `paint_paragraph` stacks the wrapped lines.
3. **Icons and lead art** — a burst-and-drone for the Ukraine card, a domed assembly for India, a globe for Sudan, a seismic trace for Turkey, and a Jakarta skyline with the Monas monument and a red-and-white flag for the lead story — are composed from the same primitives.
4. **Layout** (`build_page`) fills the masthead, the lead panel, four story cards, the Sorong strip and the black ticker band at fixed coordinates on the 1024×1024 page.
5. **PNG encoding** (`encode_png`) serialises the buffer as filter-0 scanlines and wraps them in IHDR/IDAT/IEND chunks with `zlib` (level 9) and CRCs from the standard library.

Because the program reads nothing from the clock, the network or a random source, the output is fully deterministic: run it twice and the two `entry.png` files are byte-identical (SHA-256 `f980f3627ad4a16966463d008173fd7512a812059761a1fcead11c07e6743854`).

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=w2n3ja7k&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
