# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun)
[![rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/hiepbui91/cutest-puppy/rank.svg)](https://make.fun)
[![reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/hiepbui91/cutest-puppy/reward.svg)](https://make.fun)

A program that draws one cute puppy image for the
[make.fun](https://make.fun) bounty **Draw the Cutest Puppy**
(`u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8`).

## What it does

`main.py` paints a 1024×1024 PNG of an original cream puppy — floppy
caramel ears, huge dark glossy eyes with bright highlights, a pink
heart-shaped nose, a tiny tongue peeking out, a daisy tucked by one
ear — sitting in a soft pastel meadow with a butterfly and small
flowers, under a sunny sky.

The picture is generated procedurally with pure-stdlib Python (no PIL,
no network): a small rasterizer draws gradients, circles, ellipses and
polygons, then encodes the PNG by hand with `zlib` + `struct`.

## Run it

```sh
python3 main.py
```

It writes the image to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR`
when set). The output is deterministic: no randomness, no timestamps,
so two runs produce byte-identical files.

## License

MIT — see [LICENSE](LICENSE).
