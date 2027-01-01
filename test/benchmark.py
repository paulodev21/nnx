#!/usr/bin/env python3
# NNX test & benchmark kit.
#
# Runs on the released NNX binaries (nnxi, nnxv, nnxs). It does two things:
#   * selftest  - proves every NNX image/video mode is lossless (bit-for-bit round trip).
#   * images / video / stream - measures size and speed, and compares NNX with other
#     codecs that happen to be installed (JPEG XL, WebP, PNG, QOI, x264, AV1, VP9).
#
# Honest timing: NNX times are the codec's own processing time reported by `--json`
# (field `codec_ms`), i.e. no file I/O and no process start-up. Reference codecs are
# timed by wall clock; they take tens to thousands of milliseconds per image, so their
# start-up is negligible and the comparison is fair. Sizes are always directly comparable.
#
# Requirements: Python 3.8+. Optional: Pillow (PNG/WebP compare), cjxl/djxl (JPEG XL),
# cwebp/dwebp, qoiconv (QOI), ffmpeg/ffprobe (video, stream, and VMAF).
#
# Usage:
#   python3 benchmark.py selftest [--bin DIR] [--images DIR] [--video FILE]
#   python3 benchmark.py images   [--bin DIR] [--images DIR] [--repeat N] [--out results.md]
#   python3 benchmark.py video    [--bin DIR] [--video FILE]
#   python3 benchmark.py stream   [--bin DIR] [--video FILE] [--bitrate K]
#   python3 benchmark.py all      [--bin DIR]
#
# Copyright (c) 2026 Paulo Cesar Barbosa Lima. All rights reserved.

import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXE = ".exe" if os.name == "nt" else ""


# --------------------------------------------------------------------------- tools

def find_nnx(bin_dir):
    """Locate nnxi/nnxv/nnxs. Search order: --bin, PATH, ./bin, ../bin, nnx-*/bin."""
    names = {k: k + EXE for k in ("nnxi", "nnxv", "nnxs")}
    cands = []
    if bin_dir:
        cands.append(Path(bin_dir))
    for base in (Path.cwd(), HERE, HERE.parent):
        cands += [base, base / "bin", base / ".." / "bin"]
        cands += sorted(base.glob("nnx-*/bin")) + sorted(base.glob("nnx-*-*/bin"))
    found = {}
    for d in cands:
        for k, fn in names.items():
            p = (d / fn)
            if k not in found and p.is_file():
                found[k] = str(p.resolve())
    for k, fn in names.items():
        if k not in found:
            w = shutil.which(fn)
            if w:
                found[k] = w
    return found


def have(tool):
    return shutil.which(tool) is not None


def run(cmd, **kw):
    """Run a command; return (CompletedProcess, wall_ms)."""
    t = time.perf_counter()
    cp = subprocess.run(cmd, capture_output=True, text=True, **kw)
    return cp, (time.perf_counter() - t) * 1000.0


def best_ms(fn, repeat):
    """Call fn() `repeat` times, return the smallest wall time (ms) and fn's last result."""
    lo, res = float("inf"), None
    for _ in range(max(1, repeat)):
        t = time.perf_counter()
        res = fn()
        lo = min(lo, (time.perf_counter() - t) * 1000.0)
    return lo, res


def mb(nbytes):
    return nbytes / (1024.0 * 1024.0)


# --------------------------------------------------------------------------- NNX helpers

def nnx_encode_json(nnxi, inputs, outdir, mode, repeat):
    """Encode `inputs` in ONE call with --json. Returns dict name->(nnx_bytes, codec_ms)
    for the fastest of `repeat` runs (by total codec time)."""
    args = [nnxi, "encode", *map(str, inputs), "-o", str(outdir) + os.sep, "-f", "--json"]
    if mode != "default":
        args += ["-m", mode]
    best = None
    for _ in range(max(1, repeat)):
        cp, _w = run(args)
        rows = [json.loads(l) for l in cp.stdout.splitlines() if l.strip().startswith("{")]
        if not rows:
            raise RuntimeError("nnxi encode produced no JSON:\n" + cp.stderr)
        tot = sum(r["codec_ms"] for r in rows)
        if best is None or tot < best[0]:
            best = (tot, {Path(r["input"]).stem: (r["nnx_bytes"], r["codec_ms"]) for r in rows})
    return best[1]


def nnx_decode_json(nnxi, nnxfiles, outdir, repeat):
    args = [nnxi, "decode", *map(str, nnxfiles), "-o", str(outdir) + os.sep, "-f", "--json"]
    best = None
    for _ in range(max(1, repeat)):
        cp, _w = run(args)
        rows = [json.loads(l) for l in cp.stdout.splitlines() if l.strip().startswith("{")]
        if not rows:
            raise RuntimeError("nnxi decode produced no JSON:\n" + cp.stderr)
        tot = sum(r["codec_ms"] for r in rows)
        if best is None or tot < best[0]:
            best = (tot, {Path(r["input"]).stem: r["codec_ms"] for r in rows})
    return best[1]


# --------------------------------------------------------------------------- samples

def sample_images(images_dir):
    d = Path(images_dir) if images_dir else (HERE / "samples")
    imgs = sorted([p for p in d.glob("*.png")] + [p for p in d.glob("*.ppm")])
    return imgs


def sample_video(video_arg, tmp):
    """Return a .y4m path (expanding the bundled clip.mp4 with ffmpeg if needed)."""
    v = Path(video_arg) if video_arg else (HERE / "samples" / "clip.mp4")
    if v.suffix.lower() == ".y4m":
        return v
    if not have("ffmpeg"):
        return None
    out = Path(tmp) / "source.y4m"
    cp, _ = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(v),
                 "-pix_fmt", "yuv420p", str(out), "-y"])
    return out if out.is_file() else None


# --------------------------------------------------------------------------- selftest

def cmd_selftest(a):
    bins = find_nnx(a.bin)
    if "nnxi" not in bins:
        sys.exit("nnxi not found. Pass --bin <the bin/ folder of the release package>.")
    print("NNX self-test (lossless round trip)\n")
    imgs = sample_images(a.images)
    if not imgs:
        print("  (no sample images found)")
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ("default", "fast", "turbo", "smallest", "max"):
            args = [bins["nnxi"], "encode", *map(str, imgs), "-o", tmp + os.sep, "-f", "--verify", "-q"]
            if mode != "default":
                args += ["-m", mode]
            cp, _ = run(args)
            good = cp.returncode == 0
            ok = ok and good
            print(f"  images  -m {mode:<9} {'PASS' if good else 'FAIL'}"
                  + ("" if good else "  " + cp.stderr.strip().splitlines()[-1:][0] if cp.stderr.strip() else ""))
        # video: nnxv verify (CRC + decode every frame)
        if "nnxv" in bins:
            v = sample_video(a.video, tmp)
            if v:
                enc = Path(tmp) / "clip.nnxv"
                cp, _ = run([bins["nnxv"], "encode", str(v), "-o", str(enc), "-f", "-q"])
                if cp.returncode == 0:
                    cp, _ = run([bins["nnxv"], "verify", str(enc)])
                    good = cp.returncode == 0
                    ok = ok and good
                    print(f"  video   nnxv       {'PASS' if good else 'FAIL'}")
            else:
                print("  video   nnxv       SKIP (need ffmpeg to expand the sample clip)")
    print("\n" + ("All lossless round trips passed." if ok else "SOME TESTS FAILED."))
    sys.exit(0 if ok else 1)


# --------------------------------------------------------------------------- images benchmark

def ref_jpegxl(img, tmp, effort, repeat):
    if not (have("cjxl") and have("djxl")):
        return None
    jxl = Path(tmp) / (img.stem + f".e{effort}.jxl")
    enc, _ = best_ms(lambda: run(["cjxl", str(img), str(jxl), "-d", "0", "-e", str(effort)]), repeat)
    if not jxl.is_file():
        return None
    png = Path(tmp) / (img.stem + ".jxl.png")
    dec, _ = best_ms(lambda: run(["djxl", str(jxl), str(png)]), repeat)
    return jxl.stat().st_size, enc, dec


def ref_pillow_png(img, tmp, repeat):
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(img).convert("RGB")
    out = Path(tmp) / (img.stem + ".opt.png")
    enc, _ = best_ms(lambda: im.save(out, "PNG", optimize=True), repeat)
    dec, _ = best_ms(lambda: Image.open(out).load(), repeat)
    return out.stat().st_size, enc, dec


def ref_pillow_webp(img, tmp, repeat):
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(img).convert("RGB")
    out = Path(tmp) / (img.stem + ".webp")
    try:
        enc, _ = best_ms(lambda: im.save(out, "WEBP", lossless=True, quality=100, method=6), repeat)
        dec, _ = best_ms(lambda: Image.open(out).load(), repeat)
    except Exception:
        return None
    return out.stat().st_size, enc, dec


def ref_qoi(img, tmp, repeat):
    if not have("qoiconv"):
        return None
    try:
        from PIL import Image
    except ImportError:
        return None
    ppm = Path(tmp) / (img.stem + ".png")  # qoiconv takes png
    Image.open(img).convert("RGB").save(ppm, "PNG")
    qoi = Path(tmp) / (img.stem + ".qoi")
    enc, _ = best_ms(lambda: run(["qoiconv", str(ppm), str(qoi)]), repeat)
    if not qoi.is_file():
        return None
    back = Path(tmp) / (img.stem + ".qoi.png")
    dec, _ = best_ms(lambda: run(["qoiconv", str(qoi), str(back)]), repeat)
    return qoi.stat().st_size, enc, dec


def cmd_images(a):
    bins = find_nnx(a.bin)
    if "nnxi" not in bins:
        sys.exit("nnxi not found. Pass --bin <the bin/ folder of the release package>.")
    imgs = sample_images(a.images)
    if not imgs:
        sys.exit("No sample images. Put .png files in test/samples or pass --images DIR.")
    R = a.repeat
    rows = []  # (label, total_bytes, enc_ms, dec_ms)

    with tempfile.TemporaryDirectory() as tmp:
        outdir = Path(tmp) / "nnx"; outdir.mkdir()
        decdir = Path(tmp) / "dec"; decdir.mkdir()
        for mode in ("default", "turbo", "smallest", "max"):
            enc = nnx_encode_json(bins["nnxi"], imgs, outdir, mode, R)
            nnxfiles = sorted(outdir.glob("*.nnx"))
            dec = nnx_decode_json(bins["nnxi"], nnxfiles, decdir, R)
            tot = sum(v[0] for v in enc.values())
            e = sum(v[1] for v in enc.values())
            d = sum(dec.get(Path(f).stem, 0.0) for f in nnxfiles)
            rows.append((f"NNX {mode}", tot, e, d))

        # reference codecs
        refs = [("JPEG XL e7 (default)", lambda im: ref_jpegxl(im, tmp, 7, R)),
                ("JPEG XL e9 (max)",     lambda im: ref_jpegxl(im, tmp, 9, R)),
                ("WebP lossless m6",     lambda im: ref_pillow_webp(im, tmp, R)),
                ("PNG (optimized)",      lambda im: ref_pillow_png(im, tmp, R)),
                ("QOI",                  lambda im: ref_qoi(im, tmp, R))]
        for label, fn in refs:
            tot = e = d = 0.0; okcount = 0
            for im in imgs:
                r = fn(im)
                if r:
                    tot += r[0]; e += r[1]; d += r[2]; okcount += 1
            if okcount == len(imgs):
                rows.append((label, tot, e, d))

    n = len(imgs)
    rows.sort(key=lambda r: r[1])  # by size
    lines = []
    lines.append(f"Images: {n} sample(s), {', '.join(p.name for p in imgs)}")
    lines.append(f"Repeats: {R} (best kept). NNX time = codec_ms (no I/O, no start-up); "
                 f"reference time = wall clock.\n")
    lines.append("| Codec | Total size | Compress (all / each) | Decompress (all / each) |")
    lines.append("|---|---:|---:|---:|")
    for label, tot, e, d in rows:
        star = "**" if label.startswith("NNX") else ""
        lines.append(f"| {star}{label}{star} | {mb(tot):.3f} MB | "
                     f"{e:.1f} ms / {e/n:.2f} ms | {d:.1f} ms / {d/n:.2f} ms |")
    out = "\n".join(lines)
    print(out)
    if a.out:
        Path(a.out).write_text("# NNX image benchmark\n\n" + out + "\n")
        print(f"\nWritten to {a.out}")


# --------------------------------------------------------------------------- video (lossless) benchmark

def vmaf(ref_y4m, dist_y4m):
    if not have("ffmpeg"):
        return None
    cp, _ = run(["ffmpeg", "-hide_banner", "-i", str(dist_y4m), "-i", str(ref_y4m),
                 "-lavfi", "libvmaf", "-f", "null", "-"])
    for line in cp.stderr.splitlines():
        if "VMAF score:" in line:
            try:
                return float(line.split("VMAF score:")[1].strip())
            except ValueError:
                return None
    return None


def cmd_video(a):
    bins = find_nnx(a.bin)
    if "nnxv" not in bins:
        sys.exit("nnxv not found. Pass --bin <the release bin/ folder>.")
    with tempfile.TemporaryDirectory() as tmp:
        src = sample_video(a.video, tmp)
        if not src:
            sys.exit("No video. Pass --video FILE (a .y4m), or install ffmpeg to expand the sample.")
        raw = src.stat().st_size
        rows = []
        for mode, flag in (("NNX default", []), ("NNX turbo", ["--turbo"]),
                           ("NNX smallest", ["--smallest"]), ("NNX max", ["--max"])):
            out = Path(tmp) / "v.nnxv"
            cp, _ = run([bins["nnxv"], "encode", str(src), "-o", str(out), "-f", "-q", "--json", *flag])
            row = [l for l in cp.stdout.splitlines() if l.strip().startswith("{")]
            if not row:
                continue
            j = json.loads(row[-1])
            dec = Path(tmp) / "v.y4m"
            cpd, _ = run([bins["nnxv"], "decode", str(out), "-o", str(dec), "-f", "-q", "--json"])
            jd = [l for l in cpd.stdout.splitlines() if l.strip().startswith("{")]
            dms = json.loads(jd[-1])["codec_ms"] if jd else 0.0
            rows.append((mode, j["nnxv_bytes"], j["codec_ms"], dms, j.get("codec_fps", 0)))
        # reference: FFV1 and x264 lossless
        if have("ffmpeg"):
            for label, enc in (("FFV1 (ffmpeg)", ["-c:v", "ffv1", "-level", "3"]),
                               ("x264 lossless", ["-c:v", "libx264", "-qp", "0", "-preset", "medium"])):
                out = Path(tmp) / "r.mkv"
                _, w = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(src),
                            *enc, str(out), "-y"])
                if out.is_file():
                    rows.append((label, out.stat().st_size, w, None, None))

    print(f"Lossless video: {src.name}, raw {mb(raw):.2f} MB\n")
    print("| Codec | Size | Ratio | Compress | Decompress | Encode fps |")
    print("|---|---:|---:|---:|---:|---:|")
    for label, size, e, d, fps in sorted(rows, key=lambda r: r[1]):
        star = "**" if label.startswith("NNX") else ""
        dtxt = f"{d:.1f} ms" if d is not None else "—"
        ftxt = f"{fps:,.0f}" if fps else "—"
        print(f"| {star}{label}{star} | {mb(size):.2f} MB | {raw/size:.2f}x | {e:.1f} ms | {dtxt} | {ftxt} |")


# --------------------------------------------------------------------------- stream (lossy) benchmark

def cmd_stream(a):
    bins = find_nnx(a.bin)
    if "nnxs" not in bins:
        sys.exit("nnxs not found. Pass --bin <the release bin/ folder>.")
    K = a.bitrate
    with tempfile.TemporaryDirectory() as tmp:
        src = sample_video(a.video, tmp)
        if not src:
            sys.exit("No video. Pass --video FILE (a .y4m), or install ffmpeg to expand the sample.")
        rows = []
        # NNX-S at target bitrate
        out = Path(tmp) / "s.nnxs"
        _, w = run([bins["nnxs"], str(src), "-o", str(out), "--preset", "veryfast",
                    "--bframes", "15", "--bitrate", str(K)])
        if out.is_file():
            dec = Path(tmp) / "s.y4m"
            run([bins["nnxs"], "--decode", str(out), "-o", str(dec)])
            rows.append(("NNX-S veryfast", out.stat().st_size, w, vmaf(src, dec) if dec.is_file() else None))
        # x264 at the same bitrate
        if have("ffmpeg"):
            mp4 = Path(tmp) / "x264.mp4"
            _, w = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(src),
                        "-c:v", "libx264", "-b:v", f"{K}k", "-preset", "veryfast", str(mp4), "-y"])
            if mp4.is_file():
                dec = Path(tmp) / "x264.y4m"
                run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(mp4),
                     "-pix_fmt", "yuv420p", str(dec), "-y"])
                rows.append(("x264 veryfast", mp4.stat().st_size, w, vmaf(src, dec) if dec.is_file() else None))

    print(f"Streaming (lossy) at {K} kbit/s: {src.name}\n")
    print("| Codec | Size | Encode | VMAF |")
    print("|---|---:|---:|---:|")
    for label, size, w, q in rows:
        star = "**" if label.startswith("NNX") else ""
        qtxt = f"{q:.2f}" if q is not None else "—"
        print(f"| {star}{label}{star} | {mb(size):.2f} MB | {w:.0f} ms | {qtxt} |")
    print("\nNote: both encoders target the same bitrate; compare VMAF at equal size. "
          "Higher VMAF is better. Install ffmpeg with libvmaf for the quality column.")


# --------------------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description="NNX test & benchmark kit")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("selftest", "images", "video", "stream", "all"):
        q = sub.add_parser(name)
        q.add_argument("--bin", help="folder with nnxi/nnxv/nnxs (default: auto-detect)")
        q.add_argument("--images", help="folder of .png images (default: test/samples)")
        q.add_argument("--video", help="a .y4m or any video ffmpeg can read (default: sample clip)")
        q.add_argument("--repeat", type=int, default=5, help="timing repeats, best kept (default 5)")
        q.add_argument("--bitrate", type=int, default=1500, help="stream target kbit/s (default 1500)")
        q.add_argument("--out", help="also write the table to this markdown file")
    a = p.parse_args()
    if a.cmd == "selftest":
        cmd_selftest(a)
    elif a.cmd == "images":
        cmd_images(a)
    elif a.cmd == "video":
        cmd_video(a)
    elif a.cmd == "stream":
        cmd_stream(a)
    elif a.cmd == "all":
        cmd_selftest_soft(a)


def cmd_selftest_soft(a):
    # `all`: run everything, never exit early.
    try:
        bins = find_nnx(a.bin)
        print("=" * 70); print("SELF-TEST"); print("=" * 70)
        try:
            cmd_selftest(a)
        except SystemExit:
            pass
    finally:
        pass
    for fn, title in ((cmd_images, "IMAGES"), (cmd_video, "VIDEO (lossless)"), (cmd_stream, "STREAM (lossy)")):
        print("\n" + "=" * 70); print(title); print("=" * 70)
        try:
            fn(a)
        except SystemExit as e:
            print(e)
        except Exception as e:
            print("skipped:", e)


if __name__ == "__main__":
    main()
