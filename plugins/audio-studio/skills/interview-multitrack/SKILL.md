---
name: interview-multitrack
description: Mix multi-person podcasts and interviews from separate tracks with ffmpeg - syncing remote recordings (clap or waveform offset, adelay/atrim), cleaning each speaker separately, leveling speakers to each other, avoiding double-ender echo and bleed, mixing with amix (normalize=0, weights), ducking music under voice with sidechaincompress, intro/outro music, and exporting stems. Use when someone has a Riverside/Zencastr/Zoom multi-track recording, a remote interview with local recordings, or wants music that dips under speech.
---

# Interviews and multitrack mixing

Separate tracks per speaker are the biggest quality upgrade in podcasting:
each voice gets its own clean-up and level, and crosstalk can be fixed.
Facts checked against the ffmpeg filter docs; sources in `reference.md`.

## Workflow

1. **Sync**: line the tracks up on a shared event (a clap, or the first
   word in both recordings). Shift with `adelay=1500|1500` (ms, per channel)
   or trim with `atrim=start=1.5,asetpts=PTS-STARTPTS`. Long remote recordings
   can drift; re-check sync at the end and stretch or cut in sections if
   needed.
2. **Clean each speaker** with the same chain but individual settings
   (`podcast-cleanup`): a quiet host and a noisy guest need different noise
   reduction.
3. **Level speakers to each other**: normalise each track to the same
   loudness (for example -20 LUFS) before mixing, so nobody rides the
   volume.
4. **Mix**, then normalise the mix to the delivery target
   (`loudness-delivery`).

## Mixing in ffmpeg

```bash
# two voices, no automatic level reduction
ffmpeg -i host.wav -i guest.wav -filter_complex "[0][1]amix=inputs=2:normalize=0[mix]" -map "[mix]" mix.wav
```

- `amix` divides each input's level by default (`normalize` is on): set
  `normalize=0` and control levels with `weights` or `volume`.
- `duration=longest` (default) keeps going until the longest input ends;
  `dropout_transition` smooths levels when an input ends.

## Music that ducks under voice

```bash
ffmpeg -i voice.wav -i music.wav -filter_complex \
 "[0]asplit=2[v1][v2];[1][v1]sidechaincompress=threshold=0.05:ratio=8:attack=20:release=400[duck];\
  [duck][v2]amix=inputs=2:normalize=0[out]" -map "[out]" mixed.wav
```

The voice is split: one copy drives the compressor on the music (the side
chain), the other goes into the mix. Lower `threshold` ducks more readily;
a slower `release` avoids music swelling between words.

## Problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| Echo or "phasey" voice | the guest is audible in the host's microphone too (bleed), or the call audio got recorded | gate or cut each track when that person is not speaking; record with headphones |
| Speakers out of sync later in the episode | clock drift between devices | sync in sections, or time-stretch the drifting track slightly |
| Crosstalk | both talk at once | keep both; reduce the interrupter a few dB rather than cutting |
| Music too loud on phones | mixed on full-range speakers | check on a phone; keep music well under the voice (often 15-20 dB) |

Keep a stems export (one cleaned, levelled file per speaker plus music) so
later re-edits and video versions do not start from scratch.
