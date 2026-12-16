# Audio Studio

Skills for podcast, voiceover and audiobook sound with ffmpeg on your own computer: clean up a voice, reach the
loudness that Apple Podcasts or ACX asks for, transcribe and caption locally, mix several microphones, and export
an episode with chapters and cover art.

## Try it

1. "Clean up this interview: there is a fan in the background and there are long pauses."
2. "Make episode.wav -16 LUFS for Apple Podcasts without squashing it."
3. "Will chapter01.wav pass ACX? It was rejected for its noise floor."
4. "Mix host.wav and guest.wav with intro music that ducks under the voices."

## Skills

- **podcast-cleanup**: noise, rumble, harsh "s" sounds, uneven levels and long pauses
- **loudness-delivery**: two-pass loudness with a measurement before and after
- **transcripts-captions**: local Whisper transcripts and SRT or VTT captions
- **interview-multitrack**: several microphones, music and ducking
- **audiobook-acx**: mastering to the ACX limits
- **podcast-publishing**: MP3 export with chapters, artwork and tags

## What it runs, reads and sends

- Runs two Python scripts from this folder, `loudness_check.py` and `voice_chain.py`, which start the `ffmpeg` installed on your
  computer. Other steps are ffmpeg commands that Claude shows you.
- Reads the audio files you name and writes new files. The scripts refuse to overwrite the original recording.
- Nothing is sent anywhere: the scripts make no network calls and collect no data. Whisper is optional. You install it and
  its model yourself, and it then runs locally.
- It edits recordings you already have. It does not generate speech or music.

## Requirements and help

ffmpeg and Python 3.10 or newer. Check with `ffmpeg -version`. If a filter such as `arnndn` is missing, install a full ffmpeg
build. Questions and problems: https://github.com/Viprasol-Tech/claude-audio-editing-skills/issues or support@viprasol.com.

ACX and the podcast platforms make the final decision on any file. Only edit recordings you have the right to use. MIT licence.
Made by Viprasol Tech, https://viprasol.com.
