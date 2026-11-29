---
name: podcast-cleanup
description: Clean up spoken-word audio locally with ffmpeg - high-pass for rumble, noise reduction (afftdn, or RNNoise via arnndn), de-essing, compression, shortening long pauses with silenceremove, and the right order of operations before loudness normalisation; presets for a quiet room, a noisy room and phone or online-meeting audio, plus how to judge results by ear. Includes a tested chain builder that runs ffmpeg. Use when someone wants to clean a podcast, interview, voiceover, lecture or Zoom recording, remove background noise or hum, tame harsh "s" sounds, or cut dead air.
allowed-tools: Bash(python ${CLAUDE_SKILL_DIR}/scripts/voice_chain.py *), Bash(python ${CLAUDE_SKILL_DIR}/../loudness-delivery/scripts/loudness_check.py *)
---

# Podcast and voice clean-up

Clean-up is subtraction: remove rumble, steady noise, harshness and dead air
without making the voice sound processed. Do it before loudness
normalisation (`loudness-delivery`), because every step here changes the
loudness. Facts checked against the ffmpeg filter docs (FFmpeg 9.x);
sources in `reference.md`.

## Tool

```bash
python ${CLAUDE_SKILL_DIR}/scripts/voice_chain.py talk.wav --preset clean --out talk_clean.wav
python ${CLAUDE_SKILL_DIR}/scripts/voice_chain.py zoom.m4a --preset noisy --trim-silence 0.6 --out zoom_clean.wav
python ${CLAUDE_SKILL_DIR}/scripts/voice_chain.py call.wav --preset phone --print
```

It prints the exact ffmpeg command (copy it into your own scripts), runs it,
and refuses to overwrite the input (an existing output needs `--force`). Then
normalise:

```bash
python ${CLAUDE_SKILL_DIR}/../loudness-delivery/scripts/loudness_check.py talk_clean.wav --target apple-podcasts --apply final.wav
```

## The chain and why each step is there

| Step | Filter | Settings to start from | Watch out |
|---|---|---|---|
| Rumble, handling noise | `highpass=f=80` (voice) to 100-150 (phone) | always set `f`: ffmpeg's default is 3000 Hz | too high thins the voice |
| Steady noise (fan, hum, AC) | `afftdn=nr=12:nf=-40:tn=1` | `nr` = dB of reduction, `nf` = noise floor, `tn=1` tracks changing noise | above ~15 dB the voice gets watery |
| Stronger denoise | `arnndn=m=model.rnnn` | RNNoise needs a model file (for example from the GregorR/rnnoise-models repository); `mix` < 1 blends back some original | the model is mandatory; use forward slashes in the path |
| Harsh "s" sounds | `deesser=i=0.4` | intensity 0-1 | too much gives a lisp |
| Uneven levels | `acompressor=threshold=0.1:ratio=3:attack=10:release=150` | threshold is linear (0.1 = -20 dB) | pumping if attack/release are too fast |
| Dead air | `silenceremove=stop_periods=-1:stop_duration=0.6:stop_threshold=-50dB:stop_silence=0` | negative `stop_periods` works through the whole file; pauses longer than `stop_duration` are cut to about that length (a non-zero `stop_silence` keeps extra on top) | a threshold too high eats quiet words; never trim music |
| Sample rate | `aresample=48000` | 48 kHz for video, 44.1 kHz for ACX | - |

Other useful filters: `anlmdn` (non-local means denoiser, slower), `agate`
(gate between phrases; easy to overdo), `speechnorm` and `dynaudnorm`
(speech levelling without a classic compressor), `equalizer=f=...:t=q:w=...:g=...`
(no defaults: always set every parameter).

## Rules

- Keep the original. Work on a copy in WAV or FLAC; encode to MP3/AAC only at
  the very end.
- Fix at the source first: microphone distance, room, gain. No filter brings
  back a clipped or distant recording.
- Denoise before compression: compression raises the noise floor.
- Process each speaker's track separately when you have them
  (`interview-multitrack`), then mix.
- Listen on headphones and on a phone speaker after each change; compare
  10 seconds before and after at the same loudness.
- Filler-word removal ("um", "uh") needs a word-level transcript
  (`transcripts-captions`); cut on word boundaries with short crossfades.
