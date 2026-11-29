# Sources (checked November 2026)

- Apple Podcasts audio requirements (-16 LKFS +/- 1 dB, true peak -1 dBFS, formats and bitrates): https://podcasters.apple.com/support/893-audio-requirements
- Spotify for Artists, loudness normalisation (-14 LUFS Normal, -11 Loud, -19 Quiet; -1 dBTP, -2 dBTP above -14 LUFS): https://support.spotify.com/us/artists/article/loudness-normalization/
- YouTube recommended upload encoding settings (48 kHz, AAC-LC or Opus, audio bitrates): https://support.google.com/youtube/answer/1722171
- ACX audio submission requirements: https://www.acx.com/help/article/acx-audio-submission-requirements (renders only in a browser)
- EBU R 128 (-23 LUFS, -1 dBTP): https://tech.ebu.ch/publications/r128 and https://tech.ebu.ch/loudness
- ATSC A/85 recommended practice (-24 LKFS, true peak below -2 dBTP, from the 2013 edition; the July 2026 revision's PDF was not reachable for this check, so confirm the figures there): https://www.atsc.org/wp-content/uploads/2026/07/A85-2026-07.pdf and https://www.atsc.org/news/atsc-modernizes-industry-audio-loudness-guidance-with-revision-to-a-85-recommended-practice/
- FFmpeg `loudnorm` (two-pass `measured_*`, `linear`, fall-back to dynamic, 192 kHz internal rate): https://ffmpeg.org/ffmpeg-filters.html#loudnorm
- FFmpeg `aresample` (dither_method): https://ffmpeg.org/ffmpeg-filters.html#aresample

Neither Spotify nor YouTube publishes a podcast loudness target; the
Spotify figures above are written for music. Check the platform pages
before relying on any number, as they change.
