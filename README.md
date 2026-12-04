# makefun-news-image-20261204

"The World in One Day" — a pure-stdlib Python program that draws its own one-page newspaper infographic for Friday, 4 December 2026: a hand-built rasteriser, a 5x7 bitmap font and a zlib PNG encoder render a 1024x1024 front page covering the day's lead stories (Gibran Rakabuming's resignation as Indonesia's vice president and the succession vote set for 11 December, a third straight day of Russian strikes on Kyiv, India's parliament passing the women's-reservation bills, the UAE quitting the Sudan Quad, a magnitude 5.5 earthquake in central Turkey, and the Sorong riots) with a news ticker along the bottom. Two runs produce a byte-identical PNG.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```
