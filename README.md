# NNX

**Lossless image and video compression that is faster than everything else, plus a low-latency streaming video codec.**

NNX keeps every pixel exactly and decodes to the same bytes on every platform — x86-64, ARM64, Windows and the
browser — choosing the fastest instruction set (AVX-512, AVX2, SSE4.2 or NEON) at runtime.

## Components

| Tool | What it does | Files |
|---|---|---|
| `nnxi` | lossless **images** — photos, screenshots, graphics; grayscale, alpha, 16-bit, float | `.nnx` |
| `nnxv` | lossless **video** — RGB or YUV, with the audio track kept bit-exact | `.nnxv` |
| `nnxs` | lossy **streaming video** (NNX-S) — zero-latency live, or B-frames for VOD | `.nnxs` |
| `libnnx` | the codec as a **C library** to embed in your own software (`include/nnx.h`) | |

## Features

- **Lossless** image and video — every pixel kept exactly, verified bit for bit.
- **Fast** — milliseconds per photo and per frame, often orders of magnitude faster than other lossless codecs
  at a comparable size.
- **Low-latency streaming** (NNX-S) — real time up to 4K on the CPU; competitive with modern video codecs.
- **Embeddable** — a C library for Linux, Windows and ARM; an **Android library** (`.aar`) that encodes and decodes
  images, lossless video and streams; and a decoder module for the browser and Node.js.
- **Maximum compression when you want it** — `nnxi -m max` makes photos 11.6% smaller than JPEG XL at effort 9 (Kodak set).
- **Converter** — turns NNX files into PNG, WebP, JPEG, TIFF, MP4, MKV, WebM and others.
- **Files keep opening** — a file made by any NNX version opens in every later version.
- **Portable and deterministic** — the same file decodes to identical bytes on every CPU and OS.

## Download

Get the latest build from the [**Releases**](../../releases) page:

| Package | Platform |
|---|---|
| `nnx-1.0.0-linux-x86_64.tar.gz` | x86-64 Linux (picks AVX-512 / AVX2 / SSE4.2 / plain code at start) |
| `nnx-1.0.0-linux-arm64.tar.gz` | ARM64 Linux (Raspberry Pi, ARM servers), NEON |
| `nnx-1.0.0-windows-x64.zip` | Windows 10/11 x64 |
| `nnx-1.0.0-web.tar.gz` | browser / Node.js decoder (WebAssembly) |
| `nnx-android-1.0.0.aar` | Android library — encode and decode images, lossless video and streams |

Each package is self-contained: unpack and run. `nnxv` uses `ffmpeg`/`ffprobe` (if on the PATH) to read and write
MP4, MKV, MOV and other containers.

## Quick start

```bash
nnxi photo.png                      # -> photo.nnx     (decode: nnxi photo.nnx -o out.png)
nnxv encode clip.mp4 -o clip.nnxv   # lossless video   (decode: nnxv decode clip.nnxv -o out.mkv)
nnxs --preset veryfast -B 6000 -o live.nnxs in.y4m    # stream (decode: nnxs --decode -o out.y4m live.nnxs)
nnxi convert photo.nnx -o photo.webp                  # to another format (also nnxv convert clip.nnxv -o clip.mp4)
```

Embed the C library:

```c
#include "nnx.h"
uint8_t *enc; size_t len;
nnx_encode_image(rgb, w, h, &enc, &len);   /* rgb = w*h*3 bytes; free with nnx_free() */
```

## Documentation

- **[`USAGE.md`](USAGE.md)** — full command-line reference, and how to integrate the C library, the Android `.aar`
  and the web module (Linux, Windows, ARM, browser/Node).
- **[`BENCHMARKS.md`](BENCHMARKS.md)** — measured results against JPEG XL, WebP, PNG, QOI, FFV1, UTVideo, x264,
  x265 and SVT-AV1, plus cross-platform and reliability testing.
- **[`test/`](test)** — a self-test that proves the codec is lossless (bit-for-bit round trip) and a benchmark
  script that measures size and speed and compares NNX with other codecs on your own files.
- **[`LICENSE`](LICENSE)** — terms of use (free for personal and small-business use; commercial license for larger companies).

## Performance

On a laptop CPU, one thread: NNX compresses a Kodak photo losslessly in ~1.5 ms (JPEG XL ~670 ms, WebP ~7.5 s) at a
comparable size (8% larger than JPEG XL's default effort, 2% smaller than WebP's maximum), and 4K lossless video at ~15 ms per frame. The turbo mode
takes ~0.15 ms per Kodak photo, with larger files. For streaming, `nnxs --smallest` needs on average 16% fewer bits than
x264 veryfast for the same VMAF in 720p and 1080p, and `nnxs --realtime` encodes most 4K clips at 60 to 70 frames/s on four cores.
Full tables, including where other codecs win, are in **[`BENCHMARKS.md`](BENCHMARKS.md)**.

## License

NNX is proprietary software, distributed as binaries only. It is **free** for individuals, personal and
educational use, and small organizations (annual gross revenue under US $1,000,000 — or the equivalent in any
currency — and fewer than 50 people). Larger companies, in any country, need a paid commercial license.

See **[`LICENSE`](LICENSE)** for the full terms. For commercial licensing, contact getnnx@outlook.com.

---

Copyright (c) 2026 Paulo Cesar Barbosa Lima. All rights reserved.
