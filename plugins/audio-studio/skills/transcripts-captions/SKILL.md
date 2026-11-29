---
name: transcripts-captions
description: Transcribe audio and make captions locally and free - whisper.cpp (MIT, large-v3 and large-v3-turbo, 16 kHz WAV input, SRT/VTT/JSON output, VAD), faster-whisper (CTranslate2, word timestamps, VAD filter, no SRT writer), OpenAI Whisper CLI, and ffmpeg's built-in whisper filter (FFmpeg 8.0+); choosing models, speaker labels, caption line length and timing rules, burning or muxing subtitles, show notes and filler-word lists from word timestamps. Use when someone wants a transcript, subtitles or captions for a podcast or video, word-level timings for editing, or to translate speech.
---

# Transcripts and captions

Whisper-family models run well on a laptop and are free (MIT licence). Pick
the runner by your setup, then fix the output: names, numbers and line
lengths. Facts checked November 2026; sources in `reference.md`.

## Runners

| Runner | Use when | Notes |
|---|---|---|
| **whisper.cpp** | CPU or Apple Silicon, single binary | reads flac, mp3, ogg and wav; for other formats convert first: `ffmpeg -i in.m4a -ar 16000 -ac 1 -c:a pcm_s16le in16.wav`; outputs `-osrt -ovtt -oj -otxt`; `--vad` with a Silero model skips silence |
| **faster-whisper** (Python) | NVIDIA GPU or batch jobs | `word_timestamps=True`, `vad_filter=True`; decodes with PyAV (no system ffmpeg); you write SRT yourself |
| **OpenAI Whisper** (Python) | simplest CLI | `whisper in.mp3 --model turbo --output_format srt`; `--word_timestamps True` is experimental |
| **ffmpeg `whisper` filter** | FFmpeg 8.0+ built with `--enable-whisper` | `-af "whisper=model=ggml-base.en.bin:language=en:destination=out.srt:format=srt" -f null -` |

Models: `large-v3` is the most accurate; `large-v3-turbo` (turbo) is much
faster with similar quality but is **not trained for translation**. Use an
English-only model (`.en`) for English-only content on small hardware.

## Making captions good

- **Line length**: about 32-42 characters per line, 1-2 lines per caption;
  split at phrase boundaries, not mid-phrase.
- **Timing**: captions on screen at least about 1 second; no caption longer
  than about 6-7 seconds; small gaps between consecutive captions.
- **Correct the vocabulary**: pass known names and terms as an initial prompt
  (whisper.cpp `--prompt`, faster-whisper `initial_prompt`), then
  find-and-replace the rest.
- **Speakers**: whisper.cpp has `-di` (stereo, one speaker per channel) and
  `-tdrz` (tinydiarize models); for real diarisation use a separate tool and
  merge by timestamps, or transcribe each speaker's track separately
  (`interview-multitrack`).
- **Hallucinations**: Whisper can invent text in long silences or music. VAD
  and trimming silence first reduce it; review any caption over music.

## Using the output

- **Burn in** (for social clips): `ffmpeg -i video.mp4 -vf subtitles=captions.srt out.mp4`.
- **Soft subtitles** (selectable): `ffmpeg -i video.mp4 -i captions.srt -c copy -c:s mov_text out.mp4`.
- **Show notes and chapters**: summarise the transcript, and build chapter
  times from topic changes (`podcast-publishing`).
- **Filler words**: with word timestamps, list "um/uh/you know" spans and cut
  them in the editor with short crossfades; never cut blindly.
- **Accessibility**: captions for video, a full transcript page for audio.
