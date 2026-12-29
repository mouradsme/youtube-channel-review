# youtube-channel-review

**Live page: https://mouradsme.github.io/youtube-channel-review/**

A Claude skill that reviews a YouTube channel the way a channel-level monetization reviewer would, then gives a risk rating, a fix plan and an appeal kit.

YouTube judges monetization **per channel, not per video**. This skill scores a channel against YouTube's own published policy areas:

1. Generic or repetitive ("inauthentic") content
2. Reused content
3. Unsatisfying or off-putting content
4. AI personas on sensitive topics

Every claim is labelled **Official** (stated on YouTube's help pages), **Inferred** or **Unproven**, so you can tell policy from creator folklore. Fixes change the substance of the videos; the skill does not coach detection evasion and does not promise outcomes.

## Install (Claude Code)

```
/plugin marketplace add mouradsme/youtube-channel-review
/plugin install youtube-channel-review@youtube-channel-review
```

Or copy `plugins/youtube-channel-review/skills/youtube-channel-review/` into `~/.claude/skills/`.

## Use

Ask Claude things like:

- "Review my YouTube channel @handle for monetization risk."
- "My channel was rejected for inauthentic content. What do I do?"
- "Is my series too repetitive for the Partner Program?"

## What's inside

| File | Purpose |
|---|---|
| `SKILL.md` | The workflow: intake, evidence, scoring, report, fixes, appeal kit |
| `references/official-policy.md` | What YouTube's help pages say (read 2026-12-29) |
| `references/rubric.md` | How each area is rated |
| `references/unconfirmed-claims.md` | Popular claims and how far to trust them |
| `references/appeals.md` | Deadlines, routes and what to include |
| `scripts/channel_snapshot.py` | Pulls titles, durations, views and script-similarity metrics |

The script needs Python 3 and [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) on your PATH. Node.js is optional but recent yt-dlp versions use it for caption downloads. Without the script, paste titles and a few transcripts and the skill does the comparison by reading.

## Site

The landing page lives in `docs/` (GitHub Pages). `python tools/build.py [base-url]` regenerates the policy explainers, `sitemap.xml`, `robots.txt` and `llms.txt`, and rewrites the canonical URLs, so switching to a custom domain is one command.

## Limits

- YouTube's policy pages change; re-check the live pages and your Studio dashboard for dates and thresholds.
- The script measures structure only. It cannot judge originality; the skill reads content for that.
- Nobody outside YouTube knows how a given review will go. This is an audit aid, not a guarantee.

## License

MIT
