# Contributing

Thanks for helping creators get clean, well-delivered audio with free tools. Fixes, new skills, better
checklists and corrections are all welcome.

## Ways to help

- **Fix a fact.** Platform specs and ffmpeg options change; link the official page and run any command you add. If a rule, limit
  or header is out of date, open a PR with a link to the official source.
- **Improve a skill.** Each skill is a folder in `plugins/audio-studio/skills/`
  with a `SKILL.md` (YAML frontmatter `name` + `description`, then instructions).
- **Add a skill.** Same layout. Keep `SKILL.md` under 500 lines; put long
  reference material in a separate file linked from it.
- **Improve the scripts** in `loudness-delivery/scripts` and `podcast-cleanup/scripts`.
  They must stay standard-library only and keep their `--self-test` passing.

## Before you open a PR

```bash
python tests/validate_repo.py
python plugins/audio-studio/skills/loudness-delivery/scripts/loudness_check.py --self-test
python plugins/audio-studio/skills/podcast-cleanup/scripts/voice_chain.py --self-test
```

Commands must run as written; test them on generated audio (`ffmpeg -f lavfi
-i sine=...`) or recordings you have the rights to share.

## Ground rules

- Accuracy over volume: cite official docs for platform facts.
- Licensing notes are general information, not legal advice; cite the platform's page or the ffmpeg docs.
- Never include personal data or other people's recordings without permission.
