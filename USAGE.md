# NNX — Usage Guide

Practical, task-by-task instructions for the command-line tools (`nnxi`, `nnxv`, `nnxs`),
the C library (`libnnx`), the Android library and the web module — on Linux, Windows, Android and the browser,
including how to integrate NNX into your own software. For the feature list see
`README.md`; for measurements, `BENCHMARKS.md`.

## Contents
1. [Install and run (Linux, Windows)](#1-install-and-run)
2. [Images — `nnxi`](#2-images--nnxi)
3. [Lossless video — `nnxv`](#3-lossless-video--nnxv)
4. [Streaming video — `nnxs`](#4-streaming-video--nnxs)
5. [On the web (browser and Node.js)](#5-on-the-web)
6. [Integrate NNX into your app](#6-integrate-nnx-into-your-app)
7. [Exit codes and scripting](#7-exit-codes-and-scripting)
8. [Troubleshooting](#8-troubleshooting)

The command-line options are identical on every operating system. The only differences are
how you unpack the archive, how you put the tools on your `PATH`, and the program names
(`nnxi` vs `nnxi.exe`). Any file made on one platform decodes to the same bytes on all the
others.

---

## 1. Install and run

Nothing to install — unpack the archive for your system and run the tools from `bin/`.

### Linux (x86-64 and ARM64)

Use `-linux-x86_64` on a PC, or `-linux-arm64` on ARM64 hardware (Raspberry Pi 4/5, ARM
servers, ARM64 devices).

```bash
tar xf nnx-1.0.0-linux-x86_64.tar.gz        # or nnx-1.0.0-linux-arm64.tar.gz
cd nnx-1.0.0-linux-x86_64
./bin/nnxi --version

export PATH="$PWD/bin:$PATH"                 # this shell only
sudo cp bin/nnxi bin/nnxv bin/nnxs /usr/local/bin/   # or system-wide
```

Install `ffmpeg` and `ffprobe` (e.g. `sudo apt install ffmpeg`) if you want `nnxv` to read
and write MP4/MKV/MOV. Y4M, raw RGB/YUV and PNG/PPM never need them.

### Windows

Unzip `nnx-1.0.0-windows-x64.zip` (right-click → Extract All) and open **PowerShell** or
**Command Prompt** in the extracted folder:

```powershell
cd nnx-1.0.0-windows-x64
.\bin\nnxi.exe --version
.\bin\nnxi.exe encode photo.png            # -> photo.nnx
```

To call the tools from any folder, add `bin\` to your `PATH` for the session, or permanently
in *Settings → System → About → Advanced system settings → Environment Variables*:

```powershell
$env:Path = "$PWD\bin;$env:Path"           # this window only
```

For `nnxv` to open MP4/MKV, put `ffmpeg.exe` and `ffprobe.exe` somewhere on your `PATH`
(for example the same `bin\` folder). The 4K GPU streaming profiles (`--rt60`, `--lite`,
`--quality`) run on Windows; everywhere else `nnxs --realtime` uses the CPU.

### Check it works

```bash
nnxi --help        # full options for images
nnxv --help        # video
nnxs --help        # streaming
```

---

## 2. Images — `nnxi`

Lossless still images: photos, screenshots, graphics, grayscale, alpha, 16-bit and float.
Output files use the `.nnx` extension. (On Windows, write `nnxi.exe`.)

```bash
nnxi encode photo.png                 # -> photo.nnx
nnxi decode photo.nnx -o copy.png     # -> PNG
nnxi photo.png                        # shortcut: .nnx decodes, anything else encodes
nnxi encode *.png -o out/             # batch a folder (path ending in / = directory)
nnxi encode -m max photo.png          # maximum compression
nnxi convert photo.nnx -o photo.webp  # to another format (see below)
nnxi info photo.nnx                   # format, size, dimensions
```

Decoder output follows the extension you give: `.png`, `.ppm`, `.pgm`, `.pam`, `.pfm`,
`.bmp`, `.tga`; `-o -` writes to standard output. Inputs: PNG, PPM/PGM/PAM, PFM, BMP, TGA,
GIF (first frame), JPEG, stdin. Grayscale, RGBA, 16-bit and float are kept exactly.

| Flag | Effect |
|---|---|
| `-m, --mode` | `default` (balanced); `fast`; `turbo` (fastest, larger files); `smallest` (tries every fast engine, keeps the smallest file); `max` (maximum compression: photos about 20 to 25% smaller than `default`, but a fraction of a second up to 1080p and about 1.2 s in 4K, to compress and also to open) |
| `-o <file\|dir>` | output file or folder; `-` = stdout |
| `-f` | overwrite existing files (off by default — nothing is overwritten silently) |
| `-t <n>` | threads (default: one per physical core, up to 4) |
| `--verify` | decode again and compare before writing (proves the round trip) |
| `--json` / `-q` / `-v` | JSON stats / quiet / verbose |
| `--allow-lossy` | accept inputs that cannot be stored exactly and convert them |

Writes are atomic: an interrupted run never leaves a half-written file.

### Convert to other formats

```bash
nnxi convert photo.nnx -o photo.webp       # lossless, identical pixels
nnxi convert photo.nnx -o photo.jpg        # JPEG no larger than the .nnx, at the best quality that fits
nnxi convert photo.nnx -o photo.jpg --quality 90
nnxi convert *.nnx --to png -o out/        # many at once
```

Output formats: `.png`, `.webp`, `.tiff`, `.qoi`, `.bmp`, `.tga`, `.ppm`/`.pgm`, `.pam`, `.pfm` and `.jpg`. JPEG is the only
lossy one. On screenshots and text a JPEG of the same size would look bad, so the file comes out larger than the `.nnx` and
the tool says so. Color profiles and EXIF are kept in PNG, WebP and JPEG.

WebP is usually the lossless format closest in size to the `.nnx`: 3% to 30% larger on our test images.

---

## 3. Lossless video — `nnxv`

Lossless 8-bit video with the audio copied bit-for-bit. YUV 4:2:0 sources are stored as YUV; any other format is
converted to RGB24 first. Output uses `.nnxv`.
Subcommands: `encode`, `decode`, `convert`, `info`, `verify`, `play`.

```bash
nnxv encode video.mp4 -o video.nnxv                   # anything ffmpeg can open; audio exact
nnxv encode raw.rgb -s 1920x1080 -r 30 -o v.nnxv      # raw RGB24
nnxv decode video.nnxv -o copy.mkv                    # MKV (FFV1) + original audio
nnxv decode video.nnxv --start 300 -n 60 -o clip.rgb  # 60 frames from frame 300
nnxv play video.nnxv                                  # plays with ffplay
nnxv verify video.nnxv                                # checks every frame's checksum
nnxv info video.nnxv
nnxv convert video.nnxv -o video.mp4                  # lossless H.264 + audio (needs ffmpeg)
nnxv convert video.nnxv -o video.mp4 --crf 18         # lossy, plays everywhere
```

Options: `-k` keyframe interval (default 250), `--fast` (faster), `--turbo` (fastest, larger
file), `--dense`/`--smallest` (smaller, slower), `--max` (YUV only: smallest files, for archiving;
about 0.15 s per 1080p frame on 4 cores, to encode and to decode), `--rgb` (store as RGB24 even if the source is YUV), `--no-audio`, `-s <WxH>`/`-r <fps>` for raw input,
`-t`, `--json`.

**Memory:** encoding 1080p YUV takes about 400 MB, because frames are compressed in groups. `-k 5` brings it to about 60 MB, with files of
nearly the same size on average; use it to encode several videos at once.

**Converting:** `convert` takes `.nnxv` and `.nnxs` files and writes `.mp4`, `.mkv`, `.mov`, `.webm` or `.avi`. A `.nnxv` becomes
lossless video, which some phones and browsers do not play; use `--crf 18` for those. A `.nnxs` becomes a video of about the same
size, with a small loss.

Pipes work both ways:

```bash
ffmpeg -i in.mov -f rawvideo -pix_fmt rgb24 - | nnxv encode - -s 1920x1080 -r 25 -o out.nnxv
```

---

## 4. Streaming video — `nnxs`

Lossy streaming video (NNX-S). Two modes: **zero-latency live** (I/P only, lowest delay) and
**B-frame mode** (`--bframes`, better compression for VOD, a few frames of latency). Input is
Y4M or raw I420 (any even size up to 16384×16384); output uses `.nnxs`.

```bash
nnxs --preset veryfast -B 6000 -o out.nnxs in.y4m             # live, zero latency, 6 Mbit/s
nnxs --preset faster --bframes 15 --crf 23 -o out.nnxs in.y4m # VOD, smaller
nnxs --realtime -B 9000 -o out.nnxs in_4k.y4m                 # 4K live on the CPU, zero latency
nnxs --high -o out.nnxs in_4k.y4m                             # 4K, very high quality, CPU, zero latency
nnxs --smallest --qp 28 -o out.nnxs in.y4m                    # smallest files with zero latency, CPU
nnxs --decode -o out.y4m in.nnxs                              # decode back to Y4M
ffmpeg -i in.mp4 -f yuv4mpegpipe - | nnxs --preset superfast -B 4000 -o - - > live.nnxs
```

Presets (slowest/smallest → fastest/largest): `placebo`, `veryslow`, `slower`, `slow`,
`medium`, `fast`, `faster`, `veryfast`, `superfast`, `ultrafast`.

CPU profiles, used instead of a preset (all zero latency, frame size at least 16×16):

| Profile | Use it for |
|---|---|
| `--realtime` | live video up to 4K; combine with `-B`, `--crf` or `--qp` |
| `--high` | recording, editing and fast networks: very high quality in 4K, much larger files. Default `--qp 18`; lower is better |
| `--smallest` | 720p and 1080p: much smaller files than `--realtime` at the same quality, slower to encode. `--speed 1` is faster, with files a little larger. In 4K it is not real time (about 7 to 14 frames/s on 4 cores) |

They use every physical core (`--smallest` also uses the logical ones from 2560×1440 up); add `--threads <n>` to leave some free. With no profile, preset or `--bframes`, `nnxs`
chooses by size: below 2560×1440, `--preset veryfast --bframes 15` (which adds a few frames of latency); from there up,
`--rt60` on Windows (GPU) and `--realtime` everywhere else.

Rate/quality — pick one: `-B <k>` (target kbit/s), `--crf <n>` (constant quality, lower is
better), `--qp <n>` (fixed quantizer). Others: `--bframes <n>` (`0` = zero latency; `1`–`31`
pyramid), `--vbv-maxrate`/`--vbv-bufsize`, `-I` keyframe interval,
`--fps <n[/d]>`, `--input-res <WxH>`, `--threads` (output identical for any count), `--decode`.

A stream encoded on any platform plays on any other, including the browser player below.

`.nnxs` files can be turned into MP4, MKV or WebM with `nnxv convert` (section 3).

---

## 5. On the web

The `web` package decodes NNX images (`.nnx`) and NNX-S streams (`.nnxs`) in the browser and
in Node.js, from one import. Decoding runs off the main thread in a Web Worker; the codec is
WebAssembly (SIMD) and the JavaScript is only the public bindings. **It decodes only** —
encode with the native tools. Workers and WebAssembly require `http(s)://` (not `file://`).

**Drop-in page (no build step):** serve the folder over HTTP and open `index.html`
(`index.html?src=clip.nnxs`).

**Play to a canvas:**

```js
import { NnxsPlayer } from './nnx.mjs';
const player = new NnxsPlayer(document.querySelector('canvas'), { loop: true });
await player.play('clip.nnxs');   // a URL (streamed), a File, or a ReadableStream
// player.pause(); player.resume(); player.stop();
```

**Decode frames yourself (WebCodecs-style):**

```js
import { NnxsDecoder, i420ToRGBA } from './nnx.mjs';
const dec = new NnxsDecoder({
  info:   m => {/* m.width, m.height, m.fpsNum/m.fpsDen */},
  output: f => {/* f.data (I420 Uint8Array), f.width, f.height; i420ToRGBA(...) */},
  end:    s => {}, error: e => console.error(e),
});
const r = await fetch('clip.nnxs'), rd = r.body.getReader();
for (;;) { const { done, value } = await rd.read(); if (done) break; dec.decode(value); }
dec.flush();
```

**Decode an image (.nnx):**

```js
import { decodeImage, rgbToRGBA, sniff } from './nnx.mjs';
const bytes = new Uint8Array(await (await fetch('photo.nnx')).arrayBuffer());
// sniff(bytes) -> 'image' | 'video' | 'unknown'
const img = await decodeImage(bytes);   // { data: RGB Uint8Array, width, height }
```

**Node.js:**

```js
import { readFileSync } from 'node:fs';
import { decode, decodeImage } from './nnx-node.mjs';
const video = await decode(readFileSync('clip.nnxs'));      // { width, height, fpsNum, fpsDen, frames[] (I420) }
const image = await decodeImage(readFileSync('photo.nnx')); // { width, height, data (RGB) }
```

Frame format is I420: `width*height*3/2` bytes (Y, then U, then V). See the web package's own
`README.md` and `nnx.d.ts` (TypeScript types) for the full API.

---

## 6. Integrate NNX into your app

Four ways, depending on where your app runs.

### A. Native app in C/C++ (the library)

Link against `libnnx` (static `lib/libnnx.a`, or shared `lib/libnnx.so` where provided) and
include `include/nnx.h`. Minimal round trip:

```c
#include "nnx.h"
uint8_t *enc; size_t len;
nnx_encode_image(rgb, w, h, &enc, &len);      /* rgb: w*h*3 bytes, 8-bit RGB */
uint8_t *dec; int dw, dh;
nnx_decode_image(enc, len, &dec, &dw, &dh);   /* dec: dw*dh*3 bytes */
nnx_free(enc); nnx_free(dec);
```

Also: `nnx_encode_ex`/`nnx_decode_ex` (gray, alpha, 16-bit, float, custom stride),
`nnx_seq_*` (video), `nnx_set_mode` (`NNX_MODE_DEFAULT`, `FAST`, `TURBO`, `SMALLEST`, `MAX`), `nnx_set_threads`, `nnx_simd()`. Every call returns `0`
or an `NNX_ERR_*` code with the message in `nnx_last_error()`. Full example in
`examples/example_api.c`.

**Build per platform:**

```bash
# Linux (gcc or clang), x86-64 or ARM64:
cc app.c -Iinclude lib/libnnx.a -fopenmp -lm -o app

# Windows, MinGW (gcc):
gcc app.c -Iinclude lib/libnnx.a -fopenmp -lm -lsynchronization -o app.exe

# Windows, MSVC (link the import/static lib as provided):
cl app.c /I include lib\nnx.lib
```

Notes: the library is thread-safe across independent calls; set threads with
`nnx_set_threads()`. The decoder reads only the bytes you pass and rejects corrupt/truncated
data cleanly, so it is safe to feed it untrusted files. The `.so`/`.lib` exposes only the
public `nnx_*` symbols.

### B. Web or Node app (the module)

Copy the `web` package's files into your project (or host them) and import the module. With a
bundler (Vite, webpack, Rollup, esbuild) the worker and `.wasm` resolve automatically via
`import.meta.url` — no configuration. The `package.json` ships an `exports` map, so:

```js
import { NnxsPlayer, decodeImage, isSupported } from 'nnx-s';   // browser
import { decode } from 'nnx-s/node';                             // Node.js
if (!isSupported()) { /* fall back: no WebAssembly/SIMD */ }
```

TypeScript types are included (`nnx.d.ts`, `nnx-node.d.ts`). See section 5 for the calls.

### C. Android app (the `.aar`)

`nnx-android-1.0.0.aar` encodes and decodes the three formats from Java or Kotlin, on Android 9 and newer. Copy it to `libs/`
and add `implementation files('libs/nnx-android-1.0.0.aar')`.

| Class | Use |
|---|---|
| `Nnx` | images: `encodeImage`, `decodeImage`, `probe`, `setMode` |
| `NnxVideoEncoder` / `NnxVideoDecoder` | lossless video (`.nnxv`) |
| `NnxStreamEncoder` / `NnxStreamDecoder` | streaming video (`.nnxs`) |
| `NnxYuv` | converts bitmaps and camera images to I420 |

Examples and the full API are in the Android library's own `README.md`.

### D. From any language (call the tools)

Because the tools read and write standard input/output, any language can integrate NNX by
running them as a subprocess and piping data — no bindings needed. Example in Python:

```python
import subprocess
# encode an image already in a PNG file, read the .nnx bytes back:
nnx_bytes = subprocess.run(["nnxi", "encode", "in.png", "-o", "-"],
                           capture_output=True, check=True).stdout
# decode a stream frame source straight into your pipeline:
p = subprocess.Popen(["nnxs", "--decode", "-o", "-", "clip.nnxs"], stdout=subprocess.PIPE)
# p.stdout is Y4M; read frames from it
```

The same pattern works from Node, Go, Rust, C#, shell, etc. Exit code `0` means success;
`--json` (images/video) gives machine-readable stats.

---

## 7. Exit codes and scripting

* All tools return `0` on success, non-zero on failure — they compose in scripts and build
  systems.
* `--json` (images and video) prints machine-readable statistics.
* Unknown options are rejected with a clear message instead of being ignored.
* `nnxi` and `nnxv`: `-q` silences progress. `nnxs`: use `--quiet` (there, `-q <n>` is short for `--qp`). Errors still go to
  standard error.
* `nnxi` and `nnxv` refuse to replace an existing file unless you pass `-f`; `nnxs` overwrites its output.

```bash
if nnxi encode in.png --verify -o out.nnx; then echo ok; else echo "failed"; fi
```

---

## 8. Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `nnxv` cannot open an MP4/MKV | `ffmpeg`/`ffprobe` are not on the `PATH`. Install them, or use raw Y4M / RGB. |
| "file already exists" / nothing written | `nnxi`/`nnxv`: add `-f` to allow overwriting (off by default on purpose). |
| `command not found` / not recognized | the `bin/` folder is not on your `PATH` (section 1); or run it with a path: `./bin/nnxi` (Linux), `.\bin\nnxi.exe` (Windows). |
| Slow image encoding on an old PC | that CPU lacks AVX2 or AVX-512; the pixels are identical, but encoding is slower and the file size may differ slightly. Try `-m turbo` (fast on every CPU). |
| `nnxs --realtime` uses the CPU, not the GPU | the GPU 4K profiles run on Windows only; `--realtime` always works on the CPU. |
| Input rejected by `nnxs` | it takes Y4M or raw I420 only. Convert: `ffmpeg -i in.mp4 -f yuv4mpegpipe - \| nnxs ...`. |
| Web player shows nothing | it must be served over `http(s)://`, not opened as a `file://` path; check `isSupported()`. |
| Link error about OpenMP/`synchronization` | add `-fopenmp`, and `-lsynchronization` on Windows/MinGW. |
| An image cannot be stored exactly | it is not a lossless input; pass `--allow-lossy` to convert it. |
| "made by a newer NNX" | the file uses a feature that your version does not have yet. Update NNX: newer versions open every older file. |
| `nnxv` uses too much memory | add `-k 5` when encoding (section 3). |
| A converted MP4 does not play on a phone | lossless H.264 is not supported everywhere; convert with `--crf 18`. |
| A file will not decode | it is corrupt or truncated. `nnxi` and `nnxv` checksum every image and frame and reject bad data. `nnxs` reports the damaged frames, repeats the last good picture and exits with a non-zero code. |

Run any tool with `--help` for the complete, authoritative list of options.
