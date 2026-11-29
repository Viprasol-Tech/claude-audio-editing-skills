# Sources (checked November 2026)

- Apple Podcasts audio requirements (MP3 bitrates, AAC in MP4): https://podcasters.apple.com/support/893-audio-requirements
- Apple Podcasts chapters guidance: https://podcasters.apple.com/support/5482-using-chapters-on-apple-podcasts
- ID3v2 chapter frame addendum (CHAP, CTOC): https://id3.org/id3v2-chapters-1.0
- Podcasting 2.0 `<podcast:chapters>` tag: https://podcasting2.org/docs/podcast-namespace/tags/chapters
- JSON chapters format: https://github.com/Podcastindex-org/podcast-namespace/blob/main/docs/examples/chapters/jsonChapters.md
- FFmpeg metadata and FFMETADATA chapters: https://ffmpeg.org/ffmpeg-formats.html#Metadata-2
- YouTube video chapters: https://support.google.com/youtube/answer/9884579
- YouTube Content ID: https://support.google.com/youtube/answer/2797370
- YouTube copyright claims vs. strikes: https://support.google.com/youtube/answer/6013276
- YouTube Audio Library: https://support.google.com/youtube/answer/3376882

Tested on FFmpeg 9.0.2: MP3 with cover art and ID3v2.3 tags, FFMETADATA
chapters in M4A and MP3 (read back with ffprobe; existing tags kept). Not legal advice on music
licensing.
