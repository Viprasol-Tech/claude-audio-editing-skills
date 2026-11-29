# Sources (checked November 2026)

- whisper.cpp (MIT; 16 kHz WAV input, models): https://github.com/ggml-org/whisper.cpp
- whisper.cpp CLI options (`-osrt`, `-ovtt`, `-oj`, `-otxt`, `--vad`, `--prompt`, `-di`, `-tdrz`): https://github.com/ggml-org/whisper.cpp/blob/master/examples/cli/README.md
- faster-whisper (CTranslate2, `word_timestamps`, `vad_filter`, PyAV decoding): https://github.com/SYSTRAN/faster-whisper
- OpenAI Whisper (MIT; `turbo` model not trained for translation, `--word_timestamps`): https://github.com/openai/whisper
- FFmpeg `whisper` filter (FFmpeg 8.0+, `--enable-whisper`): https://ffmpeg.org/ffmpeg-filters.html#whisper-1
- FFmpeg `subtitles` filter (burn-in): https://ffmpeg.org/ffmpeg-filters.html#subtitles-1

Caption line length and timing figures are common style-guide practice
(about 32-42 characters per line, 1-2 lines, roughly 1-7 seconds on
screen); follow your platform's or client's own guide where one exists.
