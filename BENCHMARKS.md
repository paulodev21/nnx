# NNX benchmarks

All numbers below are measured, not estimated. Unless noted otherwise they come from one laptop CPU
(Intel Core i5-1135G7), **one thread per codec**, with a lossless round trip checked bit by bit.
Times are per image or per frame. ARM numbers are from real hardware (ARM64 CPU, 2 cores at 2 GHz).

## Images

### Kodak — 24 photos, 768×512, average per photo

| Codec | Total size | Compress | Decompress |
|---|---|---|---|
| **NNX max** | **8.84 MB** | 500 ms | 520 ms |
| JPEG XL e9 (max) | 10.01 MB | 2,344 ms | 99 ms |
| JPEG XL e7 (default) | 10.13 MB | 670 ms | 98 ms |
| **NNX** default | 10.97 MB | 1.5 ms | 0.6 ms |
| JPEG XL e3 | 11.13 MB | 57 ms | 41 ms |
| WebP lossless m6 (max) | 11.20 MB | 7,563 ms | 7.1 ms |
| JPEG XL e1 (fastest) | 12.89 MB | 1.8 ms | 12.6 ms |
| **NNX turbo** | 14.02 MB | **0.15 ms** | **0.16 ms** |
| PNG (level 9) | 15.59 MB | 93 ms | 5.3 ms |
| QOI | 16.50 MB | 3.5 ms | 2.9 ms |

NNX on an AVX-512 CPU; other CPUs are listed below. Turbo is about 10× faster to compress than the default mode, with files
28% larger. The max mode (`-m max`) is the smallest of all, 11.6% below JPEG XL e9, but opens about 5× slower than it; with
4 threads it takes 0.2 to 0.3 s each way.

### Screenshots, text, charts, maps, pixel art — 10 images

| Codec | Total size | Compress | Decompress |
|---|---|---|---|
| **NNX max** | **2.92 MB** | 419 ms | 107 ms |
| **NNX default** | 3.06 MB | 3.7 ms | 2.3 ms |
| **NNX turbo** | 4.50 MB | **0.35 ms** | **0.50 ms** |
| JPEG XL e1 (fastest) | 6.98 MB | 3.8 ms | 15.8 ms |
| QOI | 7.84 MB | 3.4 ms | 3.3 ms |

Average time per image. The default mode already makes smaller files than WebP m6 (3.08 MB) and JPEG XL e9
(3.29 MB). Turbo is the fastest; on this kind of image its files are about 47% larger than the default mode's.

### 4K photos — 3840×2160, 7 camera photos, total size, average time per photo

| Codec | Total size | Compress | Decompress |
|---|---|---|---|
| JPEG XL e7 (default) | **24.37 MB** (−12%) | ~6,400 ms | — |
| **NNX default** | 27.56 MB | 69 ms | 33 ms |
| WebP lossless m4 | 28.73 MB (+4%) | ~3,400 ms | 84 ms |
| JPEG XL e1 (fastest) | 33.94 MB (+23%) | 28 ms | 187 ms |
| **NNX turbo** | 35.77 MB (+30%) | **4.9 ms** | **5.9 ms** |
| QOI | 58.36 MB (+112%) | 51 ms | 44 ms |

Percentages are relative to the NNX default mode. JPEG XL at its default effort is about 12% smaller; NNX compresses about
90× faster in the default mode and over 1,000× faster in turbo.

With 4 threads, on the same 7 photos:

| NNX mode | Total size | Compress | Decompress |
|---|---|---|---|
| max | **20.47 MB** (−26%) | 1,130 ms | 1,200 ms |
| default | 27.56 MB | 47 ms | 27 ms |

### Every CPU — Kodak, average per photo, one thread

NNX picks the best code for the processor it runs on.

| CPU class | Default mode | Turbo mode (`-m turbo`) |
|---|---|---|
| AVX-512 (recent Intel/AMD) | 10.97 MB, 1.5 / 0.6 ms | 14.02 MB, 0.15 / 0.16 ms |
| AVX2 (most PCs since 2013) | 11.24 MB, 2.4 / 2.2 ms | 14.02 MB, 0.30 / 0.23 ms |
| SSE4.2 (older PCs) | 10.97 MB, 8.5 / 5.8 ms | 14.02 MB, 0.47 / 0.37 ms |
| ARM NEON (ARM64, 2 GHz) | 11.24 MB, 6.7 / 7.7 ms | 14.02 MB, 0.54 / 0.50 ms |
| No SIMD (generic build: ARMv7, other CPUs) | 11.24 MB, 26 / 25 ms | 14.02 MB, 1.8 / 1.3 ms |

Times are compress / decompress; the x86 classes were measured on the same PC by limiting the instruction set. The file format is identical everywhere: any file opens on any CPU and
any system. For reference, on the same PC QOI takes 3.3 / 2.8 ms at 16.50 MB — turbo is faster than QOI
on every CPU class (plain C included) and its files are smaller.

### ARM, real hardware — ARM64, 2 GHz, one thread; Kodak, average per photo

| Codec | Total size | Compress | Decompress |
|---|---|---|---|
| JPEG XL e7 (default) | **10.13 MB** | 812 ms | 109 ms |
| **NNX default** | 11.24 MB | 6.7 ms | 7.7 ms |
| WebP lossless m4 | 11.34 MB | 381 ms | 8.7 ms |
| JPEG XL e1 (fastest) | 12.89 MB | 3.3 ms | 17.8 ms |
| **NNX turbo** | 14.02 MB | **0.54 ms** | **0.50 ms** |
| PNG (level 9) | 15.59 MB | 102 ms | 6.5 ms |
| QOI | 16.50 MB | 4.1 ms | 3.0 ms |

On a 4K photo NNX turbo takes 13 / 15 ms (QOI 89 / 73 ms, JPEG XL e1 62 / 382 ms).

### Many images at once — 8 processes, one thread each, images per second (compressing)

| Codec | Kodak | 1080p | 4K |
|---|---|---|---|
| **NNX turbo** | **11,134** | **1,477** | **293** |
| JPEG XL e1 (fastest) | 1,674 | 363 | 111 |
| QOI | 1,234 | 254 | 70 |
| **NNX default** | 1,053 | 212 | 49 |

On a 4-core (8-thread) laptop. Turbo files are 5% to 9% larger than JPEG XL e1's. The default mode handles fewer images than JPEG XL e1 and
QOI here; its files are about 15% smaller than JPEG XL e1's.

### Converting `.nnx` to other formats (`nnxi convert`)

Size relative to the `.nnx`; time of the whole program, including reading and writing the file.

| Image | WebP (lossless) | PNG (lossless) | JPEG | Time: WebP / PNG / JPEG |
|---|---|---|---|---|
| 4K photo | 1.15× | 1.64× | 0.82×, 56 dB | 79 / 84 / 54 ms |
| 1080p photo | 1.08× | 1.48× | 0.88×, 53 dB | 32 / 24 / 25 ms |
| 1080p screenshot | 1.14× | 3.82× | 6.72×, 45 dB | 42 / 24 / 19 ms |

## Lossless video (RGB)

### 4K, old_town, per frame

| Codec | Size | Compress | Decompress |
|---|---|---|---|
| **NNX default** | **44.3 MB** | 15.4 ms | 12.9 ms |
| FFV1 | 45.7 MB (+3%) | 346 ms | 317 ms |
| **NNX turbo** | 48.2 MB (+9%) | **12.9 ms** | **11.7 ms** |
| UTVideo | 51.6 MB (+16%) | 64 ms | 76 ms |
| x264 lossless | 97.9 MB (+121%) | 147 ms | 230 ms |

With 4 threads NNX compresses 4K at ~104 frames/s in the default mode and ~126 in turbo, and decompresses at ~176 and ~180
frames/s (medians of 5 runs). 8-bit YUV 4:2:0
video is stored natively, without conversion to RGB.

### Turbo video (`nnxv --turbo`), YUV 4:2:0, one core

Codec time per 1080p frame, computed from throughput on 1080p and 4K camera clips (ARM: the 1080p clip only). Over
17 clips the files average 47.4% of the raw size.

| CPU class | Compress | Decompress |
|---|---|---|
| x86 with AVX-512 | 0.38 ms | 0.36 ms |
| x86 with AVX2 | 0.76 ms | 0.91 ms |
| x86 with SSE4.2 | 0.99 ms | 1.00 ms |
| x86, no SIMD (plain C) | 3.8 ms | 3.3 ms |
| ARM64 NEON (2 GHz) | 1.64 ms | 1.70 ms |

Every CPU class writes the same bytes. Compression also uses several cores (`-t`).

### How many videos at once — lossless 1080p, YUV 4:2:0

The largest number of videos compressed at the same time with every one at 30 frames/s or more, on the 4-core laptop, with about
1.9 GB of memory for all of them. Two 1080p clips; the output is discarded.

| Codec | Videos at once | Limited by |
|---|---|---|
| **NNX `--turbo -k 5`** | **32 to 33** | memory |
| **NNX default `-k 5`** | **27 to 30** | CPU |
| FFVHuff | 14 | memory |
| UTVideo | 10 to 12 | CPU |
| MagicYUV | 7 | CPU |
| x264 lossless, ultrafast | 5 | CPU |

Without `-k 5` each NNX process takes about 400 MB and only 4 fit in that memory. On the clips of this test, x264 ultrafast made files 12%
smaller than NNX turbo.

## Streaming (NNX-S, lossy)

### Bits for the same quality — BD-rate (PSNR) vs SVT-AV1's fastest preset, 6 clips, one core

Speed is relative to SVT-AV1 p12 (higher = faster).

| Encoder | Bits | Speed |
|---|---|---|
| SVT-AV1 p6 | −44.7% | 0.16× |
| **NNX-S medium** | **−43.0%** | **0.20×** |
| **NNX-S faster** | **−40.3%** | **0.22×** |
| SVT-AV1 p8 | −29.8% | 0.39× |
| **NNX-S veryfast** | **−28.5%** | **0.40×** |
| x265 veryslow | −28.1% | 0.01× |
| x265 medium | −19.8% | 0.10× |
| **NNX-S superfast** | **−18.6%** | **0.78×** |
| **NNX-S ultrafast** | **−14.4%** | **0.89×** |
| SVT-AV1 p10 | −7.6% | 0.90× |
| SVT-AV1 p12 | 0% | 1.00× |

NNX-S veryfast needs about as many bits as x265 veryslow and runs about 40× faster. Against SVT-AV1 at similar speed it is
level at the slower presets (medium and p6, veryfast and p8) and smaller at the fastest (ultrafast and p10).

### Real-time CPU path (`nnxs --realtime`)

Zero-latency, CPU only, 4 threads, same target bitrate for every encoder. Quality is VMAF (0–100, higher
is better) on one typical webcam / talking-head clip (FourPeople, 60 frames), versus SVT-AV1 preset 10 (low-latency CBR)
and x264 veryfast zerolatency. On a clip this short the encoders do not all reach the target, so the bitrate each
one actually used is shown in kbit/s.

| Resolution @ target | NNX-S VMAF (kbit/s) | NNX-S fps | SVT-AV1 VMAF (kbit/s) | SVT-AV1 fps | x264 VMAF (kbit/s) | x264 fps |
|---|---|---|---|---|---|---|
| 720p @ 2 Mbit/s | 89.1 (1994) | **268** | **92.2** (2447) | 133 | 76.5 (1403) | 258 |
| 720p @ 4 Mbit/s | **94.7** (3981) | **682** | 93.4 (3605) | 136 | 89.1 (3553) | 217 |
| 720p @ 8 Mbit/s | **96.3** (7967) | **398** | 94.7 (6832) | 110 | 93.5 (7746) | 177 |
| 540p @ 2.5 Mbit/s | 94.4 (2495) | **1052** | **94.6** (2431) | 122 | 89.2 (2055) | 430 |
| 540p @ 5 Mbit/s | **96.2** (4974) | **821** | 95.5 (4315) | 131 | 94.0 (4755) | 175 |
| 360p @ 1.2 Mbit/s | 92.2 (1200) | **2086** | **94.8** (1313) | 170 | 87.3 (901) | 699 |
| 360p @ 2.5 Mbit/s | **96.0** (2490) | **1628** | 95.5 (2125) | 114 | 94.3 (2228) | 652 |

On this scene NNX-S is the fastest in every row and matches or passes SVT-AV1's VMAF at the higher bitrates; at lower
bitrates, and on very high-motion footage, SVT-AV1 gives better quality at several times the encode time.

Against x264 veryfast at exactly the same file size, over five 720p and 1080p camera clips, `--realtime` is 0.1 to 0.8 VMAF
points lower. Luma PSNR is 0.1 to 1.1 dB lower, with the larger gaps at low bitrates; chroma PSNR is level at high quality
and about 0.4 dB lower at low bitrates. The advantage of `--realtime` at these sizes is speed; for smaller files use `--smallest`
(next). In 4K `--realtime` is also smaller than x264 (below).

### Smallest files at zero latency (`nnxs --smallest`), 720p and 1080p

Size difference at equal quality, average of ten camera clips (32 frames, every frame scored); negative = NNX-S is smaller.

| Against | `--smallest`: VMAF / luma PSNR | `--smallest --speed 1`: VMAF / luma PSNR |
|---|---|---|
| x264 veryfast (with B-frames) | **−16.1%** / −5.5% | **−13.4%** / −1.8% |
| x264 veryfast, zero latency | **−26.3%** / −17.5% | **−24.0%** / −14.3% |

By clip, against x264 veryfast at equal VMAF, `--smallest` goes from −27% (old_town) to level on shields and +1% on dinner.

Encoding speed of the whole program, reading included, 4 threads on both sides, frames per second:

| Clip | `--smallest` | `--speed 1` | x264 veryfast | x264 zero latency |
|---|---|---|---|---|
| mobcal 720p | 95 | 115 | 145 | 140 |
| shields 720p | 94 | 119 | 135 | 135 |
| vidyo3 720p | 184 | 264 | 190 | 237 |
| old_town 720p | 107 | 169 | 155 | 163 |
| crowd_run 1080p | 27 | 39 | 44 | 50 |
| life 1080p | 49 | 67 | 77 | 84 |
| red_kayak 1080p | 21 | 25 | 28 | 51 |
| dinner 1080p | 78 | 79 | 50 | 81 |
| rush_hour 1080p | 37 | 69 | 53 | 68 |
| west_wind 1080p | 33 | 50 | 48 | 58 |

`--speed 1` is faster than x264 veryfast on 5 of the 10 clips and slower on the other 5. With all 8 logical threads, x264 is 20% to 40%
faster than shown (three clips measured).

In 4K (five clips), `--smallest` needs on average 45% fewer bits than x264 veryfast at equal VMAF, at 7 to 12 frames/s (`--speed 1`:
10 to 14; x264 veryfast: 8 to 12). For real-time 4K use `--realtime` or `--high`.

### 4K on the CPU, zero latency (`nnxs --realtime` and `nnxs --high`)

Five 4K camera clips on the 4-core laptop CPU, against x264 with `-tune zerolatency`. Size difference at equal quality,
over qp 20 to 36 (8 frames per clip, every frame scored); negative = NNX-S is smaller.

| `--realtime` against | Equal VMAF | Equal luma PSNR |
|---|---|---|
| x264 ultrafast | **−33% to −61%** | **−31% to −40%** |
| x264 veryfast | **−4% to −52%** | **−2% to −14%** |

At the same size as x264 veryfast, `--high` averages +0.9, +0.4 and +0.2 dB of luma PSNR and +0.1, −0.1 and −0.2 dB of
chroma PSNR at qp 18, 22 and 26. At low bitrates (qp 33 and up) chroma is about 0.4 dB below x264's.

| 4K, encode / decode, frames per second | crowd_run | park_joy | old_town_cross |
|---|---|---|---|
| `--realtime --qp 28` | 72 / 112 | 71 / 122 | 71 / 118 |
| `--realtime -B 40000` | 69 / 115 | 71 / 119 | 58 / 104 |
| `--high` (default, qp 18) | 60 / 100 | 61 / 100 | 62 / 106 |
| x264 ultrafast, crf 20 (encode) | 34 | 36 | 28 |
| x264 veryfast, crf 20 (encode) | 13 | 13 | 10 |

Medians of 5 to 8 runs of 40 frames, on an AVX-512 CPU. x264 times include reading the input. Heavier scenes are slower
(ducks_take_off: 59, 53 and about 50 frames/s encoding in the three modes), and so is a laptop that is already hot.

### ARM — ARM64, 2 cores at 2 GHz, 720p talking-head clip, 60 frames; PSNR at 1,000 kbit/s

| Encoder | PSNR | Frames/s |
|---|---|---|
| **NNX-S faster** (B-frames) | **43.3 dB** | 15 |
| **NNX-S veryfast** (B-frames) | 43.0 dB | 32 |
| **NNX-S superfast** (B-frames) | 42.7 dB | 50 |
| SVT-AV1 p8 | 41.7 dB | 15 |
| SVT-AV1 p10 | 41.5 dB | 36 |
| SVT-AV1 p12 | 41.2 dB | 66 |
| x265 fast | 40.7 dB | 21 |
| **NNX-S ultrafast** | 40.3 dB | **129** |
| x265 ultrafast | 39.6 dB | 48 |
| x264 medium | 39.3 dB | 41 |
| x264 veryfast | 38.6 dB | 94 |

One clip only (static camera, where B-frames help a lot); x264 and x265 use their default visual tuning,
which costs them some PSNR.

## Android (`.aar`)

- **Same bytes as the PC:** 36 of 36 files identical on Android 14 (x86-64 emulator), and 13 of 13 on ARM64 and on 32-bit ARM
  (emulated; ARM64 also on real hardware): images, lossless video and streams.
- **Streaming on real ARM64** (2 cores at 2 GHz, 720p, same engine as the library): about 120 frames/s in real time, 95 in high quality
  and 55 in smallest with speed 1.
- Not measured on a phone yet.

## Cross-platform interoperability

A file produced on one platform decodes to identical bytes on every other. Verified by encoding on an
x86-64 PC and on real ARM64 hardware and cross-decoding both ways:

- **Images, lossless video and streaming**: pixels are bit-exact in both directions (PC → ARM and ARM → PC).
- Lossless video and streaming files are byte-identical between the two platforms; a lossless image file's
  compressed size varies with the CPU's instruction set, but every file still decodes to identical pixels.

## Reliability

- Files made by every earlier NNX version are kept as a reference set and must open bit for bit in each new version.
- Every release is checked bit for bit on x86-64 (plain code, SSE4.2, AVX2, AVX-512 and eight emulated CPU
  generations from Core 2 to Zen), ARM64 (several emulated cores and a real ARM64 CPU) and
  Windows 11: same files, same pixels.
- Live streams were sent between Linux, Windows and ARM64 in every direction (over TCP and through pipes)
  and also decoded in the browser: the same frames everywhere.
- Image sizes from 1×1 to 8K — photos, noise, gradients, flat color, screenshots, checkerboards, gray and
  RGBA; video from 2×2 to 8K. Corrupted and truncated files are rejected cleanly (checksums on every image
  and frame; checked with AddressSanitizer and Valgrind). The decoders were fuzzed with coverage-guided
  random files (about 700,000 damaged inputs, AddressSanitizer and UndefinedBehaviorSanitizer on): no
  crash, no out-of-bounds access.

Copyright (c) 2026 Paulo Cesar Barbosa Lima. All rights reserved.
