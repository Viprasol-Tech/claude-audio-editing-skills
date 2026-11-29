# Sources (checked November 2026)

- ACX audio submission requirements (all ACX figures here need a check in a browser): https://www.acx.com/help/article/acx-audio-submission-requirements (renders only in a browser; re-check there)
- ACX blog, mastering audiobooks: https://www.acx.com/mp/blog/mastering-audiobooks-with-alex-the-audio-scientist
- FFmpeg `astats` (RMS, peak, per-window stats): https://ffmpeg.org/ffmpeg-filters.html#astats-1
- FFmpeg `alimiter` (`limit` is linear): https://ffmpeg.org/ffmpeg-filters.html#alimiter

Room-tone durations (0.5-1 s head, 1-5 s tail) are widely used practice;
confirm the current figures on ACX before upload. `loudness_check.py
--target acx` approximates ACX's checks; ACX's own analysis decides.
