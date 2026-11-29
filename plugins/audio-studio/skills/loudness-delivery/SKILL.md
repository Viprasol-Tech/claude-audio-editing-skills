---
name: loudness-delivery
description: Deliver audio at the right loudness for each platform - integrated loudness (LUFS/LKFS), true peak and loudness range explained; official targets for Apple Podcasts (-16 LKFS, -1 dBTP), Audible ACX audiobooks, EBU R128 and ATSC A/85 broadcast, and what Spotify and YouTube do and do not publish; two-pass ffmpeg loudnorm in linear mode with the resample it needs; file formats and bitrates for podcast hosts and YouTube. Includes a tested measure-and-normalise tool. Use when someone asks how loud a podcast, voiceover, audiobook or video should be, why their episode sounds quieter than others, or how to normalise audio with ffmpeg.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/loudness_check.py *)
---

# Loudness and delivery

Loudness is measured over the whole programme (integrated loudness, LUFS =
LKFS, ITU-R BS.1770), not by peak level. Hit the target in two passes:
measure, then apply an exact gain. Facts checked November 2026 on the
platforms' own pages; sources in `reference.md`.

## Tool

```bash
python ${CLAUDE_SKILL_DIR}/scripts/loudness_check.py episode.wav --target apple-podcasts
python ${CLAUDE_SKILL_DIR}/scripts/loudness_check.py episode.wav --target apple-podcasts --apply episode_-16.wav
python ${CLAUDE_SKILL_DIR}/scripts/loudness_check.py chapter01.wav --target acx
python ${CLAUDE_SKILL_DIR}/scripts/loudness_check.py voiceover.wav --lufs -18 --tp -1.5 --apply vo.wav
```

It measures with ffmpeg's `loudnorm` (pass 1, JSON), reports pass/fail,
prints or runs pass 2 with the measured values in **linear** mode, resamples
(loudnorm works at 192 kHz internally), re-measures the output, and warns if
loudnorm fell back to dynamic mode. It sets the pass-2 `LRA` above the measured
range so linear mode holds. `--target acx` measures RMS, peak and noise floor
instead (all channels). `--apply` never overwrites the input, and replaces an
existing output only with `--force`.

## Targets

| Destination | Integrated | True peak | Source |
|---|---|---|---|
| Apple Podcasts | -16 LKFS +/- 1 dB | <= -1 dBFS | Apple's podcast audio requirements |
| Podcasts generally | -16 LUFS is the common choice | -1 dBTP | no official Spotify or YouTube podcast spec exists |
| Spotify (music normalisation) | plays at -14 LUFS (Normal), -11 Loud, -19 Quiet | masters below -1 dBTP (-2 if louder than -14) | Spotify for Artists; written for music |
| YouTube | normalises playback; no official LUFS figure | - | upload 48 kHz AAC-LC/Opus |
| Audible ACX audiobooks | RMS -23 to -18 dB, peaks <= -3 dB, noise floor <= -60 dB | - | ACX; 44.1 kHz, MP3 192 kbps+ CBR, room tone head and tail |
| Broadcast, Europe (EBU R128) | -23 LUFS | -1 dBTP | EBU |
| Broadcast, US (ATSC A/85) | -24 LKFS | below -2 dBTP | ATSC |

"YouTube -14 LUFS" and "Spotify podcasts -14 LUFS" circulate widely but are
not on either platform's help pages: louder than the platform reference is
simply turned down, quieter may not be turned up.

## Two-pass loudnorm by hand

```bash
ffmpeg -i in.wav -af loudnorm=I=-16:TP=-1:LRA=11:print_format=json -f null -
# copy input_i, input_tp, input_lra, input_thresh, target_offset into pass 2,
# and set LRA above the measured input_lra (here 18.1):
ffmpeg -i in.wav -af "loudnorm=I=-16:TP=-1:LRA=18.2:measured_I=-27.6:measured_TP=-14.5:measured_LRA=18.1:measured_thresh=-39.2:offset=0.6:linear=true,aresample=48000" out.wav
```

- Linear mode applies one gain change, so the dynamics are untouched. If the
  gain needed would push peaks over the ceiling, loudnorm silently switches
  to dynamic mode: compress or limit first. It also switches when the
  measured LRA is above the `LRA` you pass, or when `measured_LRA` is 0
  (read as "not measured"): raise `LRA` in pass 2, since linear mode does
  not change the range anyway.
- Single-pass loudnorm (dynamic) is fine for live use but colours speech.
- Measure the **final** encoded file too: MP3/AAC encoding can add a few
  tenths of a dB of true peak, which is why -1 dBTP is the usual ceiling.

## Formats

- **Apple Podcasts upload**: WAV or FLAC (44.1 kHz+, 16/24-bit; mono as two
  identical channels) or MP3 (mono 96-128 kbps, stereo 128-256 kbps).
  Feed audio: MP3 or AAC in an MP4 container.
- **YouTube**: 48 kHz, AAC-LC or Opus; 128 kbps mono, 384 kbps stereo.
- **ACX**: 44.1 kHz, MP3 192 kbps or higher, constant bitrate, all files mono
  or all stereo.
- Record at 48 kHz, 24-bit; reduce bit depth only at the end, with dither
  (`-af aresample=44100:dither_method=triangular -sample_fmt s16`).
