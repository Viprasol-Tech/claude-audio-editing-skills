#!/usr/bin/env python3
"""Measure loudness with ffmpeg, check it against a delivery target, and normalise in two passes.

Part of claude-audio-editing-skills by Viprasol Tech Private Limited.

  python loudness_check.py episode.wav --target apple-podcasts            # measure + verdict + pass-2 command
  python loudness_check.py episode.wav --target apple-podcasts --apply out.wav
  python loudness_check.py chapter01.wav --target acx                      # RMS, peak, noise floor
  python loudness_check.py episode.wav --lufs -18 --tp -1.5                # custom target
  python loudness_check.py --self-test

Targets (from the platforms' own pages, November 2026 - re-check before relying):
  apple-podcasts  -16 LKFS +/-1, true peak <= -1 dBTP (BS.1770)
  ebu-r128        -23 LUFS +/-0.5, -1 dBTP (broadcast)
  atsc-a85        -24 LKFS +/-2, true peak below -2 dBTP (US broadcast)
  spotify-music   -14 LUFS playback normalisation, master true peak < -1 dBTP (music, not a podcast spec)
  acx             RMS -23..-18 dB, peak <= -3 dB, noise floor <= -60 dB, 44.1 kHz (audiobooks)
There is no official podcast loudness spec from Spotify or YouTube; -16 LUFS is
the common podcast choice.

Pass 2 uses loudnorm in linear mode with the measured values, then resamples
(loudnorm works at 192 kHz internally) and re-measures the result.
Needs ffmpeg on PATH for measuring and applying; the self-test does not.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

TARGETS = {
    "apple-podcasts": {"I": -16.0, "tol": 1.0, "TP": -1.0, "LRA": 11.0},
    "ebu-r128": {"I": -23.0, "tol": 0.5, "TP": -1.0, "LRA": 20.0},
    "atsc-a85": {"I": -24.0, "tol": 2.0, "TP": -2.0, "LRA": 20.0},
    "spotify-music": {"I": -14.0, "tol": 1.0, "TP": -1.0, "LRA": 11.0},
}
ACX = {"rms_min": -23.0, "rms_max": -18.0, "peak_max": -3.0, "noise_max": -60.0, "rate": 44100}


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({p.returncode}): {p.stderr.strip()[-400:]}")
    return p.stderr


def parse_loudnorm(stderr: str) -> dict:
    """The JSON block loudnorm prints with print_format=json (last {...} in stderr)."""
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.DOTALL)
    if not m:
        raise ValueError("no loudnorm JSON found in ffmpeg output")
    d = json.loads(m[-1])
    return {k: float(v) if k != "normalization_type" else v for k, v in d.items()}


def measure(path: str, I: float, TP: float, LRA: float) -> dict:
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
               "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"])
    return parse_loudnorm(err)


def pass2_filter(m: dict, I: float, TP: float, LRA: float, rate: int) -> str:
    # loudnorm reads measured_LRA=0 as "not measured" and silently goes dynamic; steady audio measures 0.0
    lra = max(m["input_lra"], 0.01)
    # linear mode also falls back to dynamic when measured LRA > target LRA; linear never changes LRA anyway
    LRA = min(max(LRA, round(lra + 0.1, 2)), 50.0)
    return (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={lra}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
            f":linear=true:print_format=json,aresample={rate}")


def verdict(m: dict, t: dict) -> list[str]:
    problems = []
    if abs(m["input_i"] - t["I"]) > t["tol"]:
        problems.append(f"integrated {m['input_i']:.1f} LUFS, target {t['I']:.0f} +/-{t['tol']}")
    if m["input_tp"] > t["TP"]:
        problems.append(f"true peak {m['input_tp']:.1f} dBTP above {t['TP']}")
    return problems


def acx_stats(path: str) -> dict:
    """Overall RMS and peak over all channels, and the noise floor (quietest 0.5 s window RMS), via astats."""
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af",
               "aresample=44100,astats=measure_perchannel=none:measure_overall=RMS_level+Peak_level",
               "-f", "null", "-"])
    rms = re.findall(r"RMS level dB:\s*(-?[\d.]+|-inf)", err)
    peak = re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", err)
    # per-0.5 s window RMS (p=0: no zero-padded last window); ametadata prints to stdout with file=-
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-i", path, "-vn", "-af",
                        ("aresample=44100,asetnsamples=n=22050:p=0,astats=metadata=1:reset=1"
                        ":measure_perchannel=none:measure_overall=RMS_level,"
                        "ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-"), "-f", "null", "-"],
                       check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({p.returncode}): {p.stderr.strip()[-400:]}")
    windows = [_num(x) for x in re.findall(r"RMS_level=(-?[\d.]+|-inf)", p.stdout)]
    finite = [w for w in windows if math.isfinite(w)]
    return {"rms": _num(rms[-1]) if rms else None, "peak": _num(peak[-1]) if peak else None,
            "noise_floor": min(finite) if finite else None, "windows": len(windows),
            "digital_silence": len(windows) - len(finite)}


def _db(x) -> str:
    return "n/a" if x is None else f"{x:.1f}"


def _num(x: str) -> float:
    return float("-inf") if x == "-inf" else float(x)


def acx_verdict(s: dict) -> list[str]:
    out = []
    if s["rms"] is None or not ACX["rms_min"] <= s["rms"] <= ACX["rms_max"]:
        out.append(f"RMS {_db(s['rms'])} dB outside {ACX['rms_min']}..{ACX['rms_max']}")
    if s["peak"] is None or s["peak"] > ACX["peak_max"]:
        out.append(f"peak {_db(s['peak'])} dB above {ACX['peak_max']}")
    if s["noise_floor"] is None or s["noise_floor"] > ACX["noise_max"]:
        out.append(f"noise floor {_db(s['noise_floor'])} dB above {ACX['noise_max']} (quietest 0.5 s window; "
                   "leave room tone at the head and tail)")
    if s.get("digital_silence"):
        out.append(f"digital silence in {s['digital_silence']} half-second windows: ACX rejects dead-silent "
                   "gaps; use recorded room tone instead")
    return out


def same_file(a: str, b: str) -> bool:
    """True if b would overwrite a, including different spellings (./x, case on Windows, links)."""
    if os.path.exists(a) and os.path.exists(b):
        return os.path.samefile(a, b)
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def tmp_name(out: str) -> str:
    stem, ext = os.path.splitext(out)
    return f"{stem}.part{ext}"          # keep the extension so ffmpeg picks the right format


SAMPLE = """[Parsed_loudnorm_0 @ 0x1]
{
	"input_i" : "-27.61",
	"input_tp" : "-4.47",
	"input_lra" : "18.06",
	"input_thresh" : "-39.20",
	"output_i" : "-16.58",
	"output_tp" : "-1.03",
	"output_lra" : "14.78",
	"output_thresh" : "-27.71",
	"normalization_type" : "dynamic",
	"target_offset" : "0.58"
}
"""


def _self_test() -> None:
    m = parse_loudnorm("noise " + SAMPLE)
    assert m["input_i"] == -27.61 and m["normalization_type"] == "dynamic"
    t = TARGETS["apple-podcasts"]
    assert any("integrated" in p for p in verdict(m, t))
    ok = dict(m, input_i=-16.4, input_tp=-1.5)
    assert verdict(ok, t) == []
    assert verdict(dict(ok, input_tp=-0.2), t)[0].startswith("true peak")
    f = pass2_filter(m, -16, -1, 11, 48000)
    assert "measured_I=-27.61" in f and "linear=true" in f and f.endswith("aresample=48000")
    assert "measured_LRA=0.01:" in pass2_filter(dict(m, input_lra=0.0), -16, -1, 11, 48000)
    assert "LRA=18.16:" in f, f           # target LRA raised above the measured 18.06 so linear mode holds
    assert acx_verdict({"rms": -20.0, "peak": -4.0, "noise_floor": -65.0, "windows": 10}) == []
    assert len(acx_verdict({"rms": -16.0, "peak": -1.0, "noise_floor": -50.0, "windows": 10})) == 3
    assert "digital silence" in acx_verdict({"rms": -20.0, "peak": -4.0, "noise_floor": -65.0, "windows": 10,
                                             "digital_silence": 2})[0]
    here = os.path.abspath(__file__)
    assert same_file(here, os.path.join(os.path.dirname(here), ".", os.path.basename(here)))
    if os.name == "nt":
        assert same_file(here, here.upper())
    assert not same_file(here, here + ".x")
    assert tmp_name("a/b.wav") == "a/b.part.wav"
    try:
        parse_loudnorm("no json here")
    except ValueError:
        pass
    else:
        raise AssertionError("missing JSON accepted")
    if shutil.which("ffmpeg"):           # end-to-end on a generated tone when ffmpeg is available
        import tempfile
        d = tempfile.mkdtemp()
        src, out = os.path.join(d, "tone.wav"), os.path.join(d, "out.wav")
        run(["ffmpeg", "-hide_banner", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=8:sample_rate=48000",
             "-af", "volume=-20dB", src])
        m1 = measure(src, -16, -1, 11)
        run(["ffmpeg", "-hide_banner", "-y", "-i", src, "-af", pass2_filter(m1, -16, -1, 11, 48000), out])
        m2 = measure(out, -16, -1, 11)
        assert abs(m2["input_i"] + 16) <= 1.0 and m2["input_tp"] <= -0.9, m2
        print("ffmpeg end-to-end: tone normalised to", m2["input_i"], "LUFS")
    print("loudness_check self-test passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Loudness check and two-pass normalisation with ffmpeg")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--target", choices=sorted(TARGETS) + ["acx"], default="apple-podcasts")
    ap.add_argument("--lufs", type=float, help="Custom integrated target (overrides --target)")
    ap.add_argument("--tp", type=float, default=-1.0, help="Custom true-peak ceiling with --lufs")
    ap.add_argument("--rate", type=int, default=48000, help="Output sample rate after loudnorm (44100 for ACX)")
    ap.add_argument("--apply", metavar="OUT", help="Write the normalised file and re-measure it")
    ap.add_argument("--force", action="store_true", help="Allow --apply to replace an existing output file")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        _self_test()
        return 0
    if not a.file:
        ap.print_help()
        return 2
    acx = a.target == "acx" and a.lufs is None
    err_msg = None
    if not os.path.isfile(a.file):
        err_msg = f"input not found: {a.file}"
    elif not 8000 <= a.rate <= 192000:
        err_msg = "--rate must be 8000..192000"
    elif a.apply and acx:
        err_msg = ("--apply does not master for ACX; follow the audiobook-acx mastering steps, "
                   "then re-run --target acx on the result")
    elif a.apply and (same_file(a.file, a.apply) or same_file(a.file, tmp_name(a.apply))):
        err_msg = "output would overwrite the input; choose another file name"
    elif a.apply and os.path.exists(a.apply) and not a.force:
        err_msg = f"{a.apply} exists; pass --force to replace it"
    elif not shutil.which("ffmpeg"):
        err_msg = "ffmpeg not found on PATH"
    if err_msg:
        print(f"error: {err_msg}", file=sys.stderr)
        return 2
    try:
        if acx:
            s = acx_stats(a.file)
            print(f"RMS {_db(s['rms'])} dB  peak {_db(s['peak'])} dB  noise floor {_db(s['noise_floor'])} dB ({s['windows']} windows)")
            probs = acx_verdict(s)
            print("ACX: " + ("PASS" if not probs else "FAIL\n  " + "\n  ".join(probs)))
            print("also required: 44.1 kHz, MP3 192 kbps+ CBR, room tone at head and tail, all files mono or all stereo")
            return 1 if probs else 0
        t = {"I": a.lufs, "tol": 1.0, "TP": a.tp, "LRA": 11.0} if a.lufs is not None else TARGETS[a.target]
        if not (math.isfinite(t["I"]) and -70 <= t["I"] <= -5 and -9 <= t["TP"] <= 0):
            raise ValueError("--lufs must be -70..-5 and --tp -9..0 (loudnorm limits)")
        m = measure(a.file, t["I"], t["TP"], t["LRA"])
        if not math.isfinite(m["input_i"]) or m["input_i"] <= -70:
            raise ValueError("no audio above the -70 LUFS gate (silent or nearly silent input)")
        print(f"integrated {m['input_i']:.1f} LUFS  true peak {m['input_tp']:.1f} dBTP  LRA {m['input_lra']:.1f} LU")
        probs = verdict(m, t)
        print("target: " + ("PASS" if not probs else "FAIL - " + "; ".join(probs)))
        f = pass2_filter(m, t["I"], t["TP"], t["LRA"], a.rate)
        if not a.apply:
            shown = f.replace(":print_format=json", "")
            print(f'pass 2: ffmpeg -i "{a.file}" -vn -af "{shown}" out.wav')
            return 1 if probs else 0
        tmp = tmp_name(a.apply)
        try:
            err = run(["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", a.file, "-vn", "-af", f, tmp])
            os.replace(tmp, a.apply)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        mode = parse_loudnorm(err).get("normalization_type")
        m2 = measure(a.apply, t["I"], t["TP"], t["LRA"])
        print(f"output: {m2['input_i']:.1f} LUFS, {m2['input_tp']:.1f} dBTP ({mode} mode)")
        if mode != "linear":
            print("note: loudnorm fell back to dynamic mode: the gain needed would push the true peak above "
                  "the ceiling; add a limiter before loudnorm or accept dynamic processing")
        return 1 if verdict(m2, t) else 0
    except (RuntimeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
