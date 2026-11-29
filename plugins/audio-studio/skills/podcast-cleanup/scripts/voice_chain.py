#!/usr/bin/env python3
"""Build (and optionally run) an ffmpeg voice clean-up chain for podcasts and voiceover.

Part of claude-audio-editing-skills by Viprasol Tech Private Limited.

Order: high-pass -> noise reduction -> de-ess -> compression -> (optional) silence
trim -> resample. Loudness is a separate, final step (loudness_check.py --apply),
because compression and noise reduction change it.

  python voice_chain.py talk.wav --preset clean --out talk_clean.wav
  python voice_chain.py zoom.wav --preset noisy --trim-silence 0.6 --out zoom_clean.wav
  python voice_chain.py talk.wav --preset noisy --rnnoise models/sh.rnnn --print
  python voice_chain.py --self-test

Presets (starting points; listen and adjust):
  clean   quiet room, decent microphone
  noisy   steady background noise (fans, hum, air conditioning) - afftdn, or RNNoise with --rnnoise
  phone   narrow-band call or online-meeting audio
Every filter sets its frequency/threshold explicitly: ffmpeg's highpass default is
3000 Hz, which would gut a voice.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

PRESETS = {
    "clean": {"hp": 80, "nr": None, "deess": 0.4, "comp": (-20, 3, 10, 150, 2)},
    "noisy": {"hp": 90, "nr": (12, -40), "deess": 0.4, "comp": (-22, 3, 10, 150, 2)},
    "phone": {"hp": 150, "lp": 7000, "nr": (10, -45), "deess": 0.2, "comp": (-24, 4, 5, 120, 3)},
}


def db_to_lin(db: float) -> float:
    return 10 ** (db / 20)


def build_chain(preset: str, rnnoise: str | None = None, trim_silence: float | None = None,
                rate: int = 48000) -> str:
    p = PRESETS[preset]
    f = [f"highpass=f={p['hp']}:p=2"]
    if "lp" in p:
        f.append(f"lowpass=f={p['lp']}:p=2")
    if rnnoise:
        if "'" in rnnoise:
            raise ValueError("RNNoise model path must not contain a single quote")
        # inside '...' the graph parser keeps text literal; the option parser then needs ':' escaped once
        model = rnnoise.replace("\\", "/").replace(":", "\\:")
        f.append(f"arnndn=m='{model}':mix=0.9")
    elif p["nr"]:
        nr, nf = p["nr"]
        f.append(f"afftdn=nr={nr}:nf={nf}:tn=1")
    f.append(f"deesser=i={p['deess']}:m=0.5:f=0.5")
    thr, ratio, att, rel, makeup = p["comp"]
    f.append(f"acompressor=threshold={db_to_lin(thr):.5f}:ratio={ratio}:attack={att}:release={rel}:makeup={makeup}")
    if trim_silence:
        # shorten every pause longer than trim_silence s to about trim_silence s; -50 dB counts as silence.
        # stop_duration already keeps that much of each pause, so stop_silence stays 0 (else ~2x is kept)
        f.append(f"silenceremove=stop_periods=-1:stop_duration={trim_silence}:stop_threshold=-50dB"
                 ":stop_silence=0")
    f.append(f"aresample={rate}")
    return ",".join(f)


def same_file(a: str, b: str) -> bool:
    """True if b would overwrite a, including different spellings (./x, case on Windows, links)."""
    if os.path.exists(a) and os.path.exists(b):
        return os.path.samefile(a, b)
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def command(src: str, out: str, chain: str) -> list[str]:
    return ["ffmpeg", "-hide_banner", "-y", "-i", src, "-vn", "-af", chain, out]


def _self_test() -> None:
    c = build_chain("clean")
    assert c.startswith("highpass=f=80") and "afftdn" not in c and c.endswith("aresample=48000"), c
    assert "acompressor=threshold=0.10000:ratio=3" in c, c
    n = build_chain("noisy", trim_silence=0.6)
    assert "afftdn=nr=12:nf=-40:tn=1" in n and "stop_duration=0.6" in n and "stop_silence=0" in n, n
    r = build_chain("noisy", rnnoise="C:\\models\\sh.rnnn")
    assert "arnndn=m='C\\:/models/sh.rnnn'" in r and "afftdn" not in r, r
    here = os.path.abspath(__file__)
    assert same_file(here, os.path.join(os.path.dirname(here), ".", os.path.basename(here)))
    if os.name == "nt":
        assert same_file(here, here.upper())
    assert not same_file(here, here + ".x")
    ph = build_chain("phone", rate=44100)
    assert "lowpass=f=7000" in ph and ph.endswith("aresample=44100")
    assert abs(db_to_lin(-20) - 0.1) < 1e-12
    if shutil.which("ffmpeg"):           # run each preset on generated speech-like audio
        import tempfile
        d = tempfile.mkdtemp()
        src = os.path.join(d, "in.wav")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "lavfi", "-i", "sine=frequency=180:duration=4,volume=-10dB",
                        "-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.02:duration=4",
                        "-filter_complex", "[0][1]amix=inputs=2:normalize=0", src], check=True)
        for pre in PRESETS:
            out = os.path.join(d, f"{pre}.wav")
            res = subprocess.run(command(src, out, build_chain(pre, trim_silence=0.5)) + ["-loglevel", "error"],
                                 check=False, capture_output=True, text=True)
            assert res.returncode == 0 and os.path.getsize(out) > 1000, (pre, res.stderr[-300:])
        # the escaped model path must reach arnndn intact (it then fails only because the file is absent)
        missing = os.path.join(d, "no dir", "x.rnnn")
        res = subprocess.run(command(src, os.path.join(d, "rn.wav"), build_chain("noisy", rnnoise=missing)),
                             check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
        assert res.returncode != 0 and "x.rnnn" in res.stderr and "No option name" not in res.stderr, \
            res.stderr[-300:]
        print("ffmpeg end-to-end: all presets ran; RNNoise path parsed")
    print("voice_chain self-test passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="ffmpeg voice clean-up chain")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="clean")
    ap.add_argument("--rnnoise", help="RNNoise model file for arnndn (instead of afftdn)")
    ap.add_argument("--trim-silence", type=float, help="Shorten pauses longer than N seconds to about N seconds")
    ap.add_argument("--rate", type=int, default=48000)
    ap.add_argument("--out", help="Output file (WAV/FLAC recommended before loudness normalisation)")
    ap.add_argument("--force", action="store_true", help="Allow replacing an existing output file")
    ap.add_argument("--print", action="store_true", help="Only print the ffmpeg command")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        _self_test()
        return 0
    if not a.file:
        ap.print_help()
        return 2
    if a.trim_silence is not None and not 0.1 <= a.trim_silence <= 5:
        print("error: --trim-silence must be between 0.1 and 5 seconds", file=sys.stderr)
        return 2
    if a.rnnoise and not os.path.isfile(a.rnnoise):
        print(f"error: RNNoise model not found: {a.rnnoise}", file=sys.stderr)
        return 2
    if not 8000 <= a.rate <= 192000:
        print("error: --rate must be 8000..192000", file=sys.stderr)
        return 2
    out = a.out or os.path.splitext(a.file)[0] + "_clean.wav"
    if same_file(a.file, out):
        print("error: output would overwrite the input", file=sys.stderr)
        return 2
    if os.path.exists(out) and not a.force and not a.print:
        print(f"error: {out} exists; pass --force to replace it", file=sys.stderr)
        return 2
    try:
        cmd = command(a.file, out, build_chain(a.preset, a.rnnoise, a.trim_silence, a.rate))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(" ".join(f'"{x}"' if " " in x or "|" in x else x for x in cmd))
    if a.print:
        return 0
    if not shutil.which("ffmpeg"):
        print("error: ffmpeg not found on PATH", file=sys.stderr)
        return 2
    res = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        print(res.stderr[-800:], file=sys.stderr)
        return 1
    checker = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                            "../../loudness-delivery/scripts/loudness_check.py"))
    print(f'wrote {out}; next: python "{checker}" "{out}" --target apple-podcasts --apply final.wav')
    return 0


if __name__ == "__main__":
    sys.exit(main())
