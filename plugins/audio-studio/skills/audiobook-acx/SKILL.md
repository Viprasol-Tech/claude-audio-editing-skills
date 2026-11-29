---
name: audiobook-acx
description: Produce audiobooks that pass Audible ACX technical checks - RMS between -23 and -18 dB, peaks no higher than -3 dB, noise floor at or below -60 dB, 44.1 kHz MP3 at 192 kbps or more constant bitrate, room tone at the head and tail, consistent mono or stereo - with a measurement tool, a mastering order that hits RMS without clipping, recording-room advice, chapter file conventions and the checks to repeat on every file. Use when someone is narrating or mastering an audiobook for Audible/ACX or a similar store, or an ACX upload was rejected for levels or noise.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/../loudness-delivery/scripts/loudness_check.py *)
---

# Audiobooks for ACX

ACX (Audible's production marketplace) checks every file against fixed
technical limits before human review. Most rejections are about levels and
noise floor, and both are measurable before upload. Requirements from ACX's
own material, checked November 2026; ACX's help site renders only in a
browser, so re-check it there (see `reference.md`).

## Check every file

```bash
python ${CLAUDE_SKILL_DIR}/../loudness-delivery/scripts/loudness_check.py chapter01.wav --target acx
```

It reports overall RMS, peak (all channels) and noise floor (the quietest
0.5-second window, which should be the room tone), flags digital silence,
and gives PASS/FAIL against ACX's limits. It measures; it does not master.

| Requirement | Limit |
|---|---|
| RMS level | -23 dB to -18 dB |
| Peak | -3 dB or lower |
| Noise floor | -60 dB or lower (RMS) |
| Format | MP3, 192 kbps or higher, constant bitrate, 44.1 kHz |
| Room tone | at the head and tail of each file |
| Channels | all files mono, or all files stereo |

## Mastering order that passes

1. Edit (remove mistakes, breaths if distracting, mouth clicks).
2. Light noise reduction if the floor is close to -60 dB (`podcast-cleanup`,
   `afftdn` with modest `nr`); heavy reduction sounds artificial over hours.
3. Gentle compression to even out the narration.
4. Gain to bring RMS to about -20 dB (middle of the range).
5. A limiter or peak control so peaks stay at or below -3.5 dB (margin for
   the MP3 encoder): for example `alimiter=limit=0.66:level=0` (about -3.6 dBFS;
   without `level=0` alimiter auto-levels its output back up to 0 dBFS).
6. Encode: `ffmpeg -i master.wav -ar 44100 -ac 1 -c:a libmp3lame -b:a 192k out.mp3`
   (CBR at 192 kbps).
7. Re-run the check on the **MP3**, not only the WAV.

Leave 0.5-1 second of room tone at the start and 1-5 seconds at the end of
each file (common practice; confirm current durations on ACX), and never
replace it with digital silence: a dead-silent floor is flagged as well.

## Recording

- A small, soft-furnished room beats any plug-in; turn off fans and fridges.
- Consistent microphone distance (a pop filter helps keep it).
- Record at 44.1 or 48 kHz, 24-bit, peaks around -12 dB; master to the specs
  afterwards.
- Record a minute of room tone each session for repairs.

## File conventions

One file per chapter or section, opening and closing credits as separate
files, a retail sample as its own file; name files consistently. Check
ACX's current file-length and sample rules before upload.
