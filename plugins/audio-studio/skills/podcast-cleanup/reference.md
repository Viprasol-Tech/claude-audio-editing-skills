# Sources (checked November 2026)

- FFmpeg filter documentation: https://ffmpeg.org/ffmpeg-filters.html
  - `highpass`, `lowpass` (default `f` is 3000 Hz for highpass): https://ffmpeg.org/ffmpeg-filters.html#highpass
  - `afftdn` (`nr`, `nf`, `tn`): https://ffmpeg.org/ffmpeg-filters.html#afftdn
  - `arnndn` (RNNoise; `m` model is required, `mix`): https://ffmpeg.org/ffmpeg-filters.html#arnndn
  - `deesser`: https://ffmpeg.org/ffmpeg-filters.html#deesser
  - `acompressor` (threshold is linear): https://ffmpeg.org/ffmpeg-filters.html#acompressor
  - `silenceremove` (negative `stop_periods`, `stop_silence`): https://ffmpeg.org/ffmpeg-filters.html#silenceremove
  - `anlmdn`, `agate`, `speechnorm`, `dynaudnorm`, `equalizer`: https://ffmpeg.org/ffmpeg-filters.html#anlmdn
- RNNoise models for `arnndn`: https://github.com/GregorR/rnnoise-models

Tested: every preset in `voice_chain.py` ran on FFmpeg 9.0.2 with `afftdn`.
Not tested: the `arnndn` path (no model file was available in the test
environment). Starting values in the table are common practice, not
official figures; adjust by ear.
