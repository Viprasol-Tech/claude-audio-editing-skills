# Security policy

## Reporting a vulnerability

Please report security problems privately through
[GitHub security advisories](https://github.com/Viprasol-Tech/claude-audio-editing-skills/security/advisories/new)
or by email to [support@viprasol.com](mailto:support@viprasol.com). Do not open a public issue.
We aim to reply within 3 working days.

## Scope

- The bundled scripts (`loudness_check.py`, `voice_chain.py`) run ffmpeg on local
  files you name, with arguments passed as a list (no shell). They refuse to
  overwrite the input file (in any spelling), replace an existing output only
  with `--force`, and make no network calls.
- Skill instructions that could lead an assistant to damage or overwrite a
  user's original recordings.

## Keep secrets out of chats

These skills never need API keys or accounts. Never paste hosting or
distribution credentials (podcast host, ACX, YouTube) into an issue, pull
request or chat. If a credential has been exposed, rotate it with the
provider immediately.
