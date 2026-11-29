---
name: podcast-publishing
description: Package and publish podcast episodes correctly - final encode settings (MP3 or AAC in MP4) for Apple Podcasts and podcast hosts, ID3 tags and cover art, chapters three ways (ffmpeg FFMETADATA, ID3v2 CHAP frames, Podcasting 2.0 JSON chapters, timestamps in the description) and Apple's chapter guidance, transcripts for accessibility, show notes, music licensing basics (YouTube Content ID, claims vs. strikes, Audio Library), and a pre-publish checklist. Use when someone is finishing a podcast episode, adding chapters, tagging MP3s, or choosing music for a show.
---

# Packaging and publishing a podcast

The last 10% decides how the episode looks in apps: correct encoding,
metadata, chapters and a transcript. Facts checked November 2026; sources
in `reference.md`.

## Final encode

```bash
# MP3, mono speech, 44.1 kHz, constant 128 kbps, ID3v2.3 tags + cover art
ffmpeg -i final.wav -i cover.jpg -map 0:a -map 1 -c:a libmp3lame -b:a 128k -ar 44100 -ac 1 \
  -id3v2_version 3 -metadata title="Ep 42: ..." -metadata artist="Show name" \
  -metadata:s:v title="Album cover" -metadata:s:v comment="Cover (front)" -c:v copy episode.mp3
```

- Apple's recommended MP3 bitrates: mono 96-128 kbps, stereo 128-256 kbps.
  AAC is also accepted in feeds; prefer the MP4 container.
- Normalise before encoding (`loudness-delivery`) and check the MP3's true
  peak afterwards.

## Chapters

| Method | How |
|---|---|
| In the file (ffmpeg) | an FFMETADATA file with `[CHAPTER]` blocks (`TIMEBASE=1/1000`, `START`, `END`, `title=`), added with `ffmpeg -i ep.m4a -i chapters.txt -map 0 -map_metadata 0 -map_chapters 1 -c copy out.m4a` (`-map_metadata 0` keeps the episode's own tags) |
| ID3v2 CHAP frames (MP3) | the chapter standard for MP3 (`CHAP` + `CTOC`, times in ms); ffmpeg writes them from the same file: `ffmpeg -i ep.mp3 -i chapters.txt -map 0 -map_metadata 0 -map_chapters 1 -c copy -id3v2_version 3 out.mp3`; check in a podcast app |
| Podcasting 2.0 | `<podcast:chapters url="..." type="application/json+chapters"/>` in the item, pointing to JSON with `version` and `chapters` (`startTime` in seconds, `title`, optional `img`, `url`) |
| YouTube (video podcasts) | timestamps in the description: the first at `00:00`, at least three, each chapter at least 10 seconds |

Apple's guidance: for episodes over 10 minutes, at least three chapters and
at most about 6 per hour, each at least 2 minutes, short titles (under five
words, under 45 characters). Apple can also generate chapters automatically
for English shows with a transcript (iOS 26.2 and later); chapters you supply
take priority.

## Transcripts and show notes

- Publish a transcript (accessibility and search); generate it locally
  (`transcripts-captions`) and correct names.
- Show notes: a two-line summary, chapter list, links mentioned, guest info.

## Music

- Use music you have a licence for, in writing. "Royalty free" still needs a
  licence; "fair use" is not a plan.
- On YouTube, Content ID matches can block, track or monetise the video for
  the rights holder; a claim is not a copyright strike, but a baseless dispute
  can lead to one. YouTube's Audio Library tracks are cleared for YouTube; some
  need attribution in the description; check the terms before using them
  outside YouTube.

## Pre-publish checklist

- [ ] Loudness on target, true peak checked on the encoded file.
- [ ] Clean start and end (no clicks, no cut words, music fades).
- [ ] Title, show, episode number, cover art embedded.
- [ ] Chapters (where supported) and timestamped show notes.
- [ ] Transcript published.
- [ ] Music licences on file.
- [ ] Listened once end to end at 1.5x on a phone.
