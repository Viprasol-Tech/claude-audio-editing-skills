# Changelog

All notable changes are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.0.1] - 2026-12-16

### Added
- A README inside the plugin folder: what it runs, reads and sends, example requests and help.

## [1.0.0] - 2026-11-29

### Added
- `audio-studio` Claude Code plugin with 6 skills: `podcast-cleanup`,
  `loudness-delivery`, `transcripts-captions`, `interview-multitrack`,
  `audiobook-acx`, `podcast-publishing`.
- `loudness_check.py`: ffmpeg loudnorm measurement, platform verdicts, two-pass
  linear normalisation with re-measurement, and ACX RMS/peak/noise-floor checks.
- `voice_chain.py`: ffmpeg voice clean-up chains (clean, noisy, phone presets)
  with pause trimming.
- Every ffmpeg command in the skills was run against FFmpeg 9.0.2.
