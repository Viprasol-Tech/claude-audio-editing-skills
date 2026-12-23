<div align="center">

<img src=".github/social-preview.png" alt="Claude Audio Editing Skills: Claude Code skills for podcast and voice audio with ffmpeg." width="100%">

# Claude Audio Editing Skills: Podcasts, Voiceovers and Audiobooks

Claude Code skills for podcast, voiceover and audiobook audio.

**Voice clean-up · loudness for every platform · transcripts and captions · multitrack interviews · ACX audiobooks · publishing with chapters**<br>
Studio-grade spoken audio from free, local tools: ffmpeg and Whisper, no subscriptions.

[![Stars](https://img.shields.io/github/stars/Viprasol-Tech/claude-audio-editing-skills?style=for-the-badge&logo=github&color=d9ae58)](https://github.com/Viprasol-Tech/claude-audio-editing-skills/stargazers)
[![License: MIT](https://img.shields.io/badge/license-MIT-25342f?style=for-the-badge)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skills_%2B_plugin-d97757?style=for-the-badge)](https://code.claude.com/docs/en/skills)
[![Skills](https://img.shields.io/badge/skills-6-765820?style=for-the-badge)](#-whats-inside)
[![CI](https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/claude-audio-editing-skills/ci.yml?branch=main&style=for-the-badge&label=tests)](https://github.com/Viprasol-Tech/claude-audio-editing-skills/actions/workflows/ci.yml)

[Quick start](#-quick-start) · [What's inside](#-whats-inside) · [Examples](#-just-ask) · [Scripts](#-bundled-scripts) · [Questions](#-questions-people-ask) · [Changelog](CHANGELOG.md)

</div>

---

## 💬 Just ask

Install once, then talk to Claude Code normally. The right skill loads by itself.

```text
> Clean up this Zoom interview: there's a fan in the background and long pauses.
> Make episode.wav -16 LUFS for Apple Podcasts without squashing it.
> Will chapter01.wav pass ACX? It got rejected for noise floor.
> Transcribe this episode locally and give me SRT captions and show notes.
> Mix host.wav and guest.wav with intro music that ducks under the voices.
> Export the final MP3 with cover art and chapters.
```

## 📦 What's inside

| Skill | What it does |
| --- | --- |
| 🧹 **`podcast-cleanup`** | High-pass, **noise reduction** (`afftdn` or RNNoise), de-essing, compression and **pause trimming** in the right order, with presets for quiet rooms, noisy rooms and calls. Ships a **chain builder**. |
| 🔊 **`loudness-delivery`** | **LUFS and true peak** explained; the official targets for Apple Podcasts, ACX, EBU R128 and ATSC A/85, and what Spotify and YouTube really publish; **two-pass linear loudnorm**. Ships a **checker and normaliser**. |
| 📝 **`transcripts-captions`** | Local **Whisper** (whisper.cpp, faster-whisper, OpenAI Whisper, ffmpeg's filter), model choice, caption line and timing rules, burned-in and soft subtitles. |
| 🎙️ **`interview-multitrack`** | Sync remote tracks, clean each speaker, level them, mix with `amix normalize=0`, **music that ducks** under voice with `sidechaincompress`. |
| 📚 **`audiobook-acx`** | Pass **ACX** checks: RMS -23 to -18 dB, peaks under -3 dB, noise floor under -60 dB, 192 kbps CBR, room tone, a mastering order that hits all three. |
| 🚀 **`podcast-publishing`** | Final encode, ID3 tags and cover art, **chapters** (FFMETADATA, ID3 CHAP, Podcasting 2.0 JSON), transcripts, music licensing basics, pre-publish checklist. |

Every ffmpeg command in the skills was run on FFmpeg 9.0.2. Platform figures
link to the platform's own page in each skill's `reference.md`.

## ⚡ Quick start

**Option A: Claude Code plugin (recommended)**

```bash
claude plugin marketplace add Viprasol-Tech/claude-audio-editing-skills
claude plugin install audio-studio@claude-audio-editing-skills
```

Skills are then available as `/audio-studio:<skill>` and load automatically
when your request matches.

Want every Viprasol plugin? Add the [Viprasol marketplace](https://github.com/Viprasol-Tech/claude-plugins) once:
`claude plugin marketplace add Viprasol-Tech/claude-plugins`, then
`claude plugin install <plugin>@viprasol`.

**Option B: the open `skills` installer** ([skills.sh](https://skills.sh), needs Node.js)

```bash
npx skills add Viprasol-Tech/claude-audio-editing-skills --agent claude-code
```

Choose all skills when it asks: some of them share a script.

**Option C: installer** (copies the skills to `~/.claude/skills`)

```bash
git clone https://github.com/Viprasol-Tech/claude-audio-editing-skills
cd claude-audio-editing-skills
bash install.sh                                        # macOS / Linux
powershell -ExecutionPolicy Bypass -File install.ps1   # Windows
```

No API keys, no accounts, no uploads: your audio stays on your machine. The
scripts need Python 3.10+ and [ffmpeg](https://ffmpeg.org/download.html) on
your PATH.

## 🧰 Bundled scripts

**`loudness_check.py`** - measure, judge and normalise in one go:

```text
$ python loudness_check.py episode.wav --target apple-podcasts --apply episode_-16.wav
integrated -32.5 LUFS  true peak -28.4 dBTP  LRA 0.0 LU
target: FAIL - integrated -32.5 LUFS, target -16 +/-1.0
output: -16.1 LUFS, -12.0 dBTP (linear mode)
```

Pass 2 uses the measured values in **linear** mode (one clean gain change, no
pumping), re-measures the output and warns if ffmpeg fell back to dynamic
mode. It never overwrites the input, and writes through a temporary file. `--target acx` checks an audiobook file instead:

```text
$ python loudness_check.py chapter01.wav --target acx
RMS -42.8 dB  peak -29.8 dB  noise floor -85.1 dB (14 windows)
ACX: FAIL
  RMS -42.8 dB outside -23.0..-18.0
```

**`voice_chain.py`** - a clean-up chain you can read and reuse:

```text
$ python voice_chain.py zoom.wav --preset noisy --trim-silence 0.6 --out zoom_clean.wav
ffmpeg -hide_banner -y -i zoom.wav -vn -af highpass=f=90:p=2,afftdn=nr=12:nf=-40:tn=1,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=0.07943:ratio=3:attack=10:release=150:makeup=2,silenceremove=stop_periods=-1:stop_duration=0.6:stop_threshold=-50dB:stop_silence=0,aresample=48000 zoom_clean.wav
wrote zoom_clean.wav; next: python ".../loudness-delivery/scripts/loudness_check.py" "zoom_clean.wav" --target apple-podcasts --apply final.wav
```

It never overwrites the input file; an existing output needs `--force`.

## ❓ Questions people ask

### Why does Audible ACX reject my audiobook for levels or noise floor?

ACX checks every file against fixed limits, as of November 2026. RMS must be -23 dB to -18 dB, peaks -3 dB or lower, and noise floor -60 dB or lower. Files must be MP3, 192 kbps or higher, constant bitrate, 44.1 kHz. ACX's own analysis decides, so re-check its help page in a browser.
[More on this](plugins/audio-studio/skills/audiobook-acx/SKILL.md)

### Why does ffmpeg loudnorm switch to dynamic mode in my two-pass linear normalisation?

FFmpeg loudnorm silently switches to dynamic mode in three cases. The gain needed would push peaks over the ceiling, the measured LRA is above the `LRA` you pass, or `measured_LRA` is 0, which is read as not measured. Compress or limit first, or raise `LRA` in pass 2.
[More on this](plugins/audio-studio/skills/loudness-delivery/SKILL.md)

### Is there an official -14 LUFS loudness target for Spotify podcasts or YouTube?

No. Neither Spotify nor YouTube publishes a podcast loudness target, and the Spotify figures are written for music. For music, Spotify plays at -14 LUFS on Normal, -11 Loud and -19 Quiet. YouTube normalises playback with no official LUFS figure. This was checked in November 2026.
[More on this](plugins/audio-studio/skills/loudness-delivery/SKILL.md)

### How many chapters does Apple Podcasts want in a podcast episode?

For episodes over 10 minutes, Apple's guidance is at least three chapters and at most about 6 per hour. Each chapter should be at least 2 minutes, with short titles under five words and under 45 characters. Apple can also generate chapters automatically for English shows with a transcript, on iOS 26.2 and later.
[More on this](plugins/audio-studio/skills/podcast-publishing/SKILL.md)

Answers come from the linked skills, checked in November and December 2026. Rules, fees and limits change, so confirm one before you rely on it.

## 🗂️ Repository layout

```text
.claude-plugin/marketplace.json          marketplace manifest
plugins/audio-studio/
  .claude-plugin/plugin.json             plugin manifest
  skills/<skill>/SKILL.md                one folder per skill
  skills/<skill>/reference.md            sources
  skills/loudness-delivery/scripts/loudness_check.py
  skills/podcast-cleanup/scripts/voice_chain.py
tests/validate_repo.py                   CI: manifests, frontmatter, links, scripts
```

## ⚠️ Disclaimer

Platform requirements change; check the linked pages before a deadline.
Music licensing notes are general information, not legal advice. Viprasol
Tech is not affiliated with Apple, Spotify, YouTube, Audible/ACX, the EBU,
ATSC, FFmpeg or OpenAI.

## 🤝 Contributing

Corrections that link the platform's page or the ffmpeg docs, and commands
you have actually run, are the most valuable contribution. See
[CONTRIBUTING.md](CONTRIBUTING.md) and run `python tests/validate_repo.py`
before opening a PR. More free Claude Code packs from Viprasol:
[claude-image-editing-skills](https://github.com/Viprasol-Tech/claude-image-editing-skills) ·
[claude-youtube-analytics-skills](https://github.com/Viprasol-Tech/claude-youtube-analytics-skills) ·
[claude-mt5-skills](https://github.com/Viprasol-Tech/claude-mt5-skills) ·
[claude-trading-risk-skills](https://github.com/Viprasol-Tech/claude-trading-risk-skills) ·
[claude-execution-tca-skills](https://github.com/Viprasol-Tech/claude-execution-tca-skills) ·
[claude-discord-bot-skills](https://github.com/Viprasol-Tech/claude-discord-bot-skills) ·
[claude-freqtrade-skills](https://github.com/Viprasol-Tech/claude-freqtrade-skills) ·
[claude-whatsapp-business-skills](https://github.com/Viprasol-Tech/claude-whatsapp-business-skills) ·
[claude-telegram-bot-skills](https://github.com/Viprasol-Tech/claude-telegram-bot-skills) ·
[claude-broker-api-skills](https://github.com/Viprasol-Tech/claude-broker-api-skills) ·
[claude-backtesting-skills](https://github.com/Viprasol-Tech/claude-backtesting-skills) ·
[claude-prediction-market-skills](https://github.com/Viprasol-Tech/claude-prediction-market-skills) ·
[claude-video-editing-skills](https://github.com/Viprasol-Tech/claude-video-editing-skills) ·
[claude-voice-agent-skills](https://github.com/Viprasol-Tech/claude-voice-agent-skills) ·
[claude-ml-trading-skills](https://github.com/Viprasol-Tech/claude-ml-trading-skills) ·
[claude-ai-trading-agent-skills](https://github.com/Viprasol-Tech/claude-ai-trading-agent-skills) ·
[claude-trading-skills](https://github.com/Viprasol-Tech/claude-trading-skills) ·
[claude-options-trading-skills](https://github.com/Viprasol-Tech/claude-options-trading-skills) ·
[claude-prop-firm-skills](https://github.com/Viprasol-Tech/claude-prop-firm-skills) ·
[claude-market-data-skills](https://github.com/Viprasol-Tech/claude-market-data-skills) ·
[claude-tradingview-automation-skills](https://github.com/Viprasol-Tech/claude-tradingview-automation-skills) ·
[claude-crypto-bot-skills](https://github.com/Viprasol-Tech/claude-crypto-bot-skills) ·
[claude-fintech-skills](https://github.com/Viprasol-Tech/claude-fintech-skills) ·
[claude-india-stack-skills](https://github.com/Viprasol-Tech/claude-india-stack-skills).

## 📬 Contact — Viprasol Tech Private Limited

Need an audio or video production pipeline automated? We build them.

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

## License

[MIT](LICENSE) © 2026 Viprasol Tech Private Limited
