# NNX test & benchmark kit

A single script, [`benchmark.py`](benchmark.py), that runs on the released NNX binaries and

1. **proves the codec is lossless** (bit-for-bit round trip, every image mode plus video), and
2. **measures size and speed**, comparing NNX with any other codecs installed on your machine
   (JPEG XL, WebP, PNG, QOI, x264, AV1, VP9).

It needs only Python 3.8+. Everything else is optional and auto-detected.

## Quick start

1. Download a release package for your platform from the
   [Releases page](https://github.com/paulodev21/nnx/releases) and unpack it. It contains
   `bin/nnxi`, `bin/nnxv`, `bin/nnxs` (on Windows, `.exe`).
2. From this `test/` folder:

```bash
python3 benchmark.py selftest --bin /path/to/nnx-1.0.0-<platform>/bin
python3 benchmark.py images   --bin /path/to/nnx-1.0.0-<platform>/bin
python3 benchmark.py video    --bin /path/to/nnx-1.0.0-<platform>/bin
python3 benchmark.py stream   --bin /path/to/nnx-1.0.0-<platform>/bin
python3 benchmark.py all      --bin /path/to/nnx-1.0.0-<platform>/bin
```

If `nnxi`/`nnxv`/`nnxs` are already on your `PATH`, or you run from inside an unpacked
package, you can drop `--bin` and the script finds them.

## Commands

| Command | What it does |
|---|---|
| `selftest` | Encodes then decodes each sample and compares bit for bit. Prints `PASS`/`FAIL`. |
| `images`   | Size and encode/decode time for every NNX image mode, next to JPEG XL / WebP / PNG / QOI. |
| `video`    | Lossless `.nnxv` vs FFV1 and x264 lossless: size, ratio, speed. |
| `stream`   | Lossy `.nnxs` vs x264 at the same bitrate: size and VMAF quality. |
| `all`      | Runs all of the above. |

Useful options: `--images DIR` (your own `.png` folder), `--video FILE` (your own clip,
`.y4m` or anything ffmpeg reads), `--bitrate K` (stream target), `--repeat N` (timing runs,
best kept), `--out results.md` (also write the table to a file).

## How timing is measured (and why it is fair)

NNX times are the codec's **own** processing time, reported by the binaries' `--json` output
(`codec_ms`): no file I/O, no process start-up. Reference codecs are timed by wall clock; they
take tens to thousands of milliseconds per image, so their start-up is negligible and the
comparison is apples to apples. **Sizes are always directly comparable.** Each codec runs with
its default settings; install more reference codecs to see more rows.

## About the bundled samples

The files in [`samples/`](samples) are **real, public-domain** imagery from NASA / NASA-JPL-Caltech,
resized and trimmed so the kit runs on real content out of the box (see [`samples/LICENSE`](samples/LICENSE)):

* `saturn.png`, `jupiter.png`, `mars-surface.png` — real photographs, 1024 px.
* `clip.mp4` — a short real video clip (expanded to raw frames with ffmpeg at run time).

These are only a few small images and a short clip. **For a benchmark tuned to your use case, point
the kit at your own content** (`--images`, `--video`) — for example screenshots, UI captures or
higher-resolution footage. The full measured results are in [`../BENCHMARKS.md`](../BENCHMARKS.md).

## Optional reference codecs

* JPEG XL — `cjxl`, `djxl`
* WebP — `cwebp`, `dwebp` (or Python `Pillow`)
* PNG — Python `Pillow`
* QOI — `qoiconv`
* Video / streaming / VMAF — `ffmpeg`, `ffprobe` built with `libx264`, `libaom`, `libvpx`, `libvmaf`

Copyright (c) 2026 Paulo Cesar Barbosa Lima. All rights reserved.
