---
name: youtube-channel-review
description: Audit a YouTube channel against YouTube's monetization policies (generic or repetitive "inauthentic" content, reused content, unsatisfying content, AI personas) the way a channel-level reviewer would, then give a risk rating, evidence, and a fix plan that changes substance rather than surface. Also builds the appeal kit after a demonetization or rejection. Use whenever the user mentions a channel being demonetized, flagged, rejected from the Partner Program, "inauthentic content", "repetitive content", "reused content", "mass-produced" or "AI slop" warnings, asks whether their channel or series is at risk, wants a pre-emptive channel check before applying to monetize, or wants to appeal. Use it even if they only paste a channel link and ask "is this safe?".
---

# YouTube channel review

YouTube judges monetization **per channel, not per video**. A creator who asks "which video got me demonetized?" is asking the wrong question, and the useful answer is a picture of how the whole channel reads to a reviewer: do the videos feel like copies of one template, or like separate pieces of work with a human behind them?

This skill reproduces that channel-level view, scores it honestly, and turns the findings into changes that make the channel genuinely different. It does not help a channel look different to a detector while staying the same underneath. That would not survive a human reviewer, and the policy is aimed at exactly that.

## Evidence tiers (read this before advising anything)

Much of what circulates about YouTube channel review is guesswork. Label every claim you make with one of three tiers so the user knows what to trust:

- **Official**: stated on YouTube's own help pages. See `references/official-policy.md`.
- **Inferred**: plausible from patents, press interviews or experience, but never confirmed by YouTube. See `references/unconfirmed-claims.md`.
- **Unproven**: sold as fact by creators but with no support.

The policy is applied by reviewers reading your channel, so what they can actually see is the right target: titles, thumbnails, the most-viewed and newest videos, the About text, and how the videos relate to each other. If you can't tell which tier something belongs to, say so rather than rounding up.

## Workflow

### 1. Intake

Find out which situation this is, because the output differs:

- **Pre-emptive check**: not flagged, wants to know the risk (or is about to apply to the Partner Program).
- **Flagged or demonetized**: wants the likely cause and a recovery plan. Ask for the exact wording of the email or Studio notice, since it names the policy.
- **Rejected application**: same, plus the reapply timing.

Get the channel URL or handle. If the user runs several channels, review each separately. Ask whether they use AI for scripts, voices or visuals, and whether videos come from a repeating format or series, since those are where the policy bites hardest. Do not ask for more than that; the data will answer the rest.

### 2. Gather evidence

Run the snapshot script for the objective signals, then read actual content for the judgement calls. Numbers only show structure; whether a series has real variety is something you have to read to know.

```
python "<skill-folder>/scripts/channel_snapshot.py" "<@handle or channel URL>" --videos 30 --transcripts 6 --out "<scratch-folder>/snapshot.json"
```

`<skill-folder>` is this skill's own folder (the base directory shown when the skill loads, wherever it was installed). Pass a `/shorts` URL such as `https://www.youtube.com/@handle/shorts` to measure the Shorts tab, which the default `/videos` tab leaves out.

The script needs `yt-dlp`. It pulls the last N uploads (titles, durations, views), and for a sample of videos downloads auto-captions to measure how alike the scripts are. Caption downloads sometimes get rate-limited (HTTP 429); the script keeps what it got and reports what failed. If it cannot run, ask the user to paste 15 recent titles and the scripts or transcripts of three videos, and do the comparison by reading.

Then read, yourself:
- the **About/description** text and the channel's stated theme,
- the **three most-viewed** and **three newest** videos' titles, descriptions and, where captions exist, the first and last 30 seconds of narration (reviewers are known to look at exactly these),
- at least **two scripts side by side**: how each opens, how the middle is built, how each ends.

### 3. Score the four policy areas

Use the rubric in `references/rubric.md`. Rate each area Low / Medium / High risk and cite the specific evidence (a title list, a percentage from the script, a quoted opening line). A rating with no evidence is an opinion.

1. **Generic or repetitive (inauthentic) content**: template-like structure, minimal variation, interchangeable videos.
2. **Reused content**: clips, compilations, reactions or re-uploads without substantive original input.
3. **Unsatisfying or off-putting content**: stitched-together clips, shock bait, content that exists only to surprise.
4. **AI personas on sensitive topics**: AI presented as a human expert on health, legal, finance or politics.

AI use is not itself the problem. Official examples allow AI for editing scripts or visualizing a unique character and narrative the creator invented; they disallow AI content made from generic or unoriginal templates. So judge the *originality of what the AI is producing*, not whether it was used.

### 4. Report

Write the report in this shape, brief and plain:

```
# <Channel> - channel review
Overall risk: Low / Medium / High   (one sentence why)
Evidence quality: what you could and could not check

## Findings
For each policy area: rating, the evidence, and the tier (Official / Inferred).

## What a reviewer would likely notice first
Three concrete things, quoted from the channel.

## Fix plan
Ordered by impact. Each fix is a change in substance (see below).

## What not to bother with
Cosmetic changes that will not move the risk.

## Evidence to keep
Files and records worth saving in case of an appeal.
```

Be willing to say a channel looks fine. Inflating risk to look thorough sends people off to rework healthy channels.

### 5. Fix plan: substance over surface

The test for any fix is: *would a human who watched three videos say they are different pieces of work?* Fixes that pass:

- **Vary the script architecture**, not the wording. Different structures per episode (cold open on an object, start from the ending, a question that gets answered late, a list that breaks its own pattern), different lengths, different endings. A fixed prompt reused for every script is the most common cause; change the brief per video, and put real research or a real point of view into each one.
- **Add information the template could not produce**: your own research, interviews, footage, analysis, a real opinion. This is what the official examples call "narrative, commentary, or educational value".
- **Series are allowed if each episode has its own storyline, focus or concept.** A repeating intro and outro is fine when the bulk differs. A character repeating the same situation with the same outcome is the disallowed form.
- **Rewrite the About text** with specifics: who makes this, how, and what the channel offers that others do not.
- **Do not turn the one viral video into the whole channel's format.** One or two follow-ups is normal; a channel of clones reads as a template.
- **Reused footage needs visible transformation**: commentary, the creator on screen or explaining what they added, real editing.

Fixes that do not help on their own, so do not sell them as the answer: changing thumbnail colors, rotating thumbnail layouts or title formulas, swapping one hook line. Variety in packaging is fine as a habit and costs nothing, but it fixes nothing if the videos underneath are copies. Say this plainly when the user is hoping for a quick trick.

### 6. If already flagged: the appeal kit

Details and deadlines are in `references/appeals.md`. The short form: appeal from Studio (Earn tab), do **not** delete videos first because the channel is judged as it stands, and aim the appeal at the channel as a whole. Help the user assemble:

- a list of the policy sections addressed, with one concrete example each,
- proof of human production: project files, editing timelines, raw footage, script drafts with revision history, voice recording sessions, research notes,
- a short, calm explanation of what makes each series different, with example videos,
- if a video appeal is the route: a script for the under-5-minute unlisted video (channel URL in the first 30 seconds, show the work being made on screen).

Remind them the policy pages and deadlines change, and to confirm dates in their own Studio monetization overview.

## Guardrails

- **No evasion coaching.** If asked how to avoid detection while keeping the same content, how to hide that several channels share an owner, or how to pass review without changing the videos, decline that part and offer the substantive route instead. Multi-channel ownership is reviewed, and trying to hide it is a separate policy problem.
- **Never promise an outcome.** Nobody outside YouTube knows how a review will go. Give ratings and reasons, not guarantees.
- **Do not repeat unconfirmed claims as fact.** In particular: that reviewers are third-party contractors, that a specific patent describes the live review tool, that quality and AI voices are ignored, and numeric "confidence scores". See `references/unconfirmed-claims.md`.
- **Sell nothing.** Do not steer the user to paid courses or communities. The policy pages are free and sufficient.
- **Respect privacy.** Only analyse channels the user owns or has permission to review, or public channels for the user's own learning. Do not use findings to target someone else's channel.

## Files

- `references/official-policy.md`: what YouTube's pages say, with examples allowed and disallowed.
- `references/rubric.md`: how to rate each area and what counts as evidence.
- `references/unconfirmed-claims.md`: claims from creator videos, and how far to trust each.
- `references/appeals.md`: deadlines, routes, and what to include.
- `scripts/channel_snapshot.py`: pulls titles, durations, views and script-similarity metrics.
