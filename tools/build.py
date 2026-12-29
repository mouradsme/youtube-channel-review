#!/usr/bin/env python3
"""Regenerate the SEO/AEO/GEO files for the GitHub Pages site in docs/.

  python tools/build.py                       # uses the base URL stored in docs/.base
  python tools/build.py https://review.example.com   # switch to a custom domain

Generates: docs/policy/*.html, docs/sitemap.xml, docs/robots.txt, docs/llms.txt,
and rewrites the old base URL inside docs/index.html (canonical, Open Graph, JSON-LD).
"""
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
BASE_FILE = DOCS / ".base"
DEFAULT_BASE = "https://mouradsme.github.io/youtube-channel-review"
CHECKED = "2026-12-29"
POLICY_SRC = "https://support.google.com/youtube/answer/1311392"
APPEAL_SRC = "https://support.google.com/youtube/answer/9564590"
REPO = "https://github.com/mouradsme/youtube-channel-review"

old_base = BASE_FILE.read_text().strip() if BASE_FILE.exists() else DEFAULT_BASE
base = (sys.argv[1] if len(sys.argv) > 1 else old_base).rstrip("/")

PAGES = [
    {
        "slug": "inauthentic-content",
        "title": "What is inauthentic content on YouTube?",
        "h1": "What is “inauthentic content” on YouTube?",
        "short": ("Inauthentic content is YouTube's name for repetitive or mass-produced content that cannot be monetized. "
                  "YouTube renamed the policy from “repetitious content” on 15 July 2025 and called it a minor update. "
                  "Its page describes content that looks made with a template, or that feels repetitive after several videos in a row from the same channel."),
        "scope": ("It is judged at channel level. YouTube says reviewers cannot check every video and may focus on a channel's main theme, "
                  "most-viewed and newest videos, share of watch time, metadata and About section."),
        "allowed": ["The same intro and outro across videos, if the bulk of each video differs.",
                    "Similar content, such as a character series or a product-review channel, where each video has its own storyline, focus or concept."],
        "not_allowed": ["Similar or repetitive content with low educational value, commentary or narrative, or minimal variation between videos.",
                        "Videos where characters repeat the same situation with the same outcome (a highly similar storyline template).",
                        "Image slideshows, templated storylines or scrolling text with little or no narrative, commentary or educational value.",
                        "AI-generated content made from generic or unoriginal templates."],
        "rate": ["Title skeletons and shared openers or closers across uploads.",
                 "How tightly video lengths cluster.",
                 "How alike the scripts are: openings, closings and word-for-word overlap between captions.",
                 "Whether the story or argument structure changes with the subject, which has to be read, not counted."],
        "change": ["Vary the script architecture, not just the wording: different structures, lengths and endings.",
                   "Add information a template could not produce: your own research, footage, analysis or point of view.",
                   "Give each episode its own storyline or concept, and make a recurring twist the exception.",
                   "Write a specific About text, and keep timelines and drafts as proof of how you work.",
                   "Do not rely on cosmetic changes such as thumbnail colours or title formulas. There is no evidence they fix a templated channel."],
        "related": ["reused-content", "unsatisfying-content"],
    },
    {
        "slug": "reused-content",
        "title": "What counts as reused content on YouTube?",
        "h1": "What counts as reused content on YouTube?",
        "short": ("Reused content is material that is mainly someone else's, such as clips, compilations, reactions or re-uploads. "
                  "It can monetize only when you add real original value like commentary, a changed storyline or substantive editing. "
                  "The policy applies to the channel as a whole, even with the original creator's permission, and it is separate from copyright."),
        "scope": ("YouTube says that if some videos break the rules, or it cannot tell that you made the content, monetization can be removed from the entire channel."),
        "allowed": ["Clips used for critical review, and reaction videos with real commentary.",
                    "A movie scene with rewritten dialogue or a changed voiceover, or edited footage with an added storyline.",
                    "Sports replays that explain the moves.",
                    "Reused material where the creator is visible or explains what they added, and visibly substantive editing."],
        "not_allowed": ["Clips from a show edited with little or no narrative.",
                        "Compilations from other social sites and collections of other artists' songs.",
                        "Content many other creators have uploaded, or copied content with no substantive change.",
                        "Reaction videos driven by non-verbal reactions with no voice commentary.",
                        "Content that only reads out other people's text, such as website text or news feeds."],
        "rate": ["For each video: what did the creator add that the source did not have?",
                 "Whether narration adds analysis, whether the creator appears or explains the changes, and whether the editing is visibly substantive.",
                 "The share of the channel made of clips, compilations or re-uploads."],
        "change": ["Add commentary, analysis or a storyline that the source did not contain.",
                   "Show the work: appear on screen or explain what you changed and why.",
                   "Replace compilations and re-uploads with transformed, original pieces.",
                   "Remember permission from the original owner does not change the rating."],
        "related": ["inauthentic-content", "unsatisfying-content"],
    },
    {
        "slug": "unsatisfying-content",
        "title": "What is unsatisfying or off-putting content on YouTube?",
        "h1": "What is “unsatisfying or off-putting” content on YouTube?",
        "short": ("Unsatisfying or off-putting content is a monetization-policy area aimed at videos that exist to surprise or shock rather than to tell or teach something coherent, "
                  "such as unrelated or inconsistent AI clips stitched together. "
                  "YouTube's page also lists AI uses that are fine: visualising a unique character and narrative you invented, editing your scripts, or generating a unique background visual."),
        "scope": ("Like the other areas, it is applied to the channel as a whole."),
        "allowed": ["Using AI to visualise a unique character and narrative you invented.",
                    "Using AI to edit your video scripts or generate a unique background visual."],
        "not_allowed": ["Videos that stitch together unrelated or inconsistent AI clips to surprise or shock viewers."],
        "rate": ["Whether the clips serve one coherent, intended story or idea.",
                 "Whether the video exists to shock, or to tell or teach something."],
        "change": ["Build each video around a single coherent narrative or point.",
                   "Make the AI serve your own invented story or script, not randomness.",
                   "Cut clips that exist only to surprise."],
        "related": ["inauthentic-content", "ai-personas"],
    },
    {
        "slug": "ai-personas",
        "title": "Are AI personas allowed on monetized YouTube channels?",
        "h1": "Are AI personas allowed on monetized YouTube channels?",
        "short": ("Not when they pose as human experts on sensitive topics. "
                  "YouTube says channels using AI personas that present as human experts on health, legal, finance or politics will not be allowed to monetize, "
                  "with examples such as an AI “doctor”, AI podcast hosts giving financial guidance, and AI personas giving legal advice."),
        "scope": ("The examples on the page concern presenting as a human professional on those topics. Check the live page for the current wording."),
        "allowed": ["AI narration of facts, stories and entertainment, which is not what the page's examples describe. This is a reading of the examples, so confirm it on YouTube Help."],
        "not_allowed": ["An AI “doctor” giving health guidance.",
                        "AI podcast hosts giving financial guidance.",
                        "AI personas giving legal advice."],
        "rate": ["Whether the channel gives health, legal, finance or political guidance at all. If not, the area is rated not applicable.",
                 "Whether an AI voice or avatar presents itself as a human professional giving that guidance."],
        "change": ["Avoid presenting an AI voice or avatar as a human professional giving advice on these topics.",
                   "Disclose AI use clearly in descriptions, as good practice."],
        "related": ["unsatisfying-content", "inauthentic-content"],
    },
]
BY_SLUG = {p["slug"]: p for p in PAGES}
e = html.escape


def li(items):
    return "".join(f"<li>{e(x)}</li>" for x in items)


def page_html(p):
    url = f"{base}/policy/{p['slug']}.html"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": url, "url": url, "name": p["title"], "description": p["short"],
             "dateModified": CHECKED, "inLanguage": "en",
             "isPartOf": {"@type": "WebSite", "url": base + "/", "name": "youtube-channel-review"},
             "citation": [POLICY_SRC, APPEAL_SRC]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "youtube-channel-review", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": p["h1"], "item": url}]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": p["title"], "acceptedAnswer": {"@type": "Answer", "text": p["short"]}}]},
        ],
    }
    related = "".join(
        f'<li><a href="{r}.html">{e(BY_SLUG[r]["h1"])}</a></li>' for r in p["related"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])} | youtube-channel-review</title>
<meta name="description" content="{e(p['short'][:300])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="youtube-channel-review">
<meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['short'][:200])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23201c17'/%3E%3Crect x='17' y='17' width='9' height='7' rx='1.5' fill='%23e0502b'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Hanken+Grotesk:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="top"><a class="logo" href="../">youtube-channel-review</a><a class="back" href="../#policy">All policy areas</a></header>
<main>
<nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> / <span>{e(p['h1'])}</span></nav>
<article>
<h1>{e(p['h1'])}</h1>
<p class="short"><strong>Short answer.</strong> {e(p['short'])}</p>
<p class="meta">Source: <a href="{POLICY_SRC}" rel="noopener">YouTube Help, channel monetization policies</a>. Paraphrased; last checked {CHECKED}. Policy pages change, so confirm on the live page.</p>
<h2>How it is applied</h2>
<p>{e(p['scope'])}</p>
<div class="cols">
<section><h2 class="ok">Allowed</h2><ul>{li(p['allowed'])}</ul></section>
<section><h2 class="no">Not allowed</h2><ul>{li(p['not_allowed'])}</ul></section>
</div>
<h2>How youtube-channel-review rates it</h2>
<p>The skill rates this area Low, Medium or High and cites the evidence behind each rating. It looks at:</p>
<ul>{li(p['rate'])}</ul>
<p>Every claim is labelled Official (stated on YouTube's own pages), Inferred or Unproven, so you can tell policy from folklore. The skill gives no guarantees about how a review will go.</p>
<h2>What to change</h2>
<ul>{li(p['change'])}</ul>
<h2>Related</h2>
<ul>{related}</ul>
<p class="cta"><a class="btn" href="../#install">Install the skill</a> <a class="btn ghost" href="{REPO}" rel="noopener">View on GitHub</a></p>
<h2>Sources</h2>
<ul class="src"><li><a href="{POLICY_SRC}" rel="noopener">YouTube Help: YouTube channel monetization policies</a></li><li><a href="{APPEAL_SRC}" rel="noopener">YouTube Help: Appeal a YouTube Partner Program suspension or application rejection</a></li></ul>
</article>
</main>
<footer>MIT · <a href="https://github.com/mouradsme" rel="noopener">mouradsme</a> · <a href="../">Home</a></footer>
</body>
</html>
"""


(DOCS / "policy").mkdir(exist_ok=True)
for p in PAGES:
    (DOCS / "policy" / f"{p['slug']}.html").write_text(page_html(p), encoding="utf-8", newline="\n")

urls = [base + "/"] + [f"{base}/policy/{p['slug']}.html" for p in PAGES]
(DOCS / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{CHECKED}</lastmod></url>\n" for u in urls)
    + "</urlset>\n", encoding="utf-8", newline="\n")
(DOCS / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8", newline="\n")

llms = f"""# youtube-channel-review

> A free, open-source Claude skill that reviews a YouTube channel the way a monetization reviewer reads it, as one body of work. It scores four policy areas, labels every claim Official, Inferred or Unproven, and returns a risk rating, a fix plan and an appeal kit. It gives no guarantees and does not coach detection evasion.

Policy facts come from YouTube's own help pages, paraphrased and last checked {CHECKED}. Confirm anything important on the live pages.

## Explainers
""" + "".join(f"- [{p['h1']}]({base}/policy/{p['slug']}.html): {p['short'].split('. ')[0].rstrip('.')}.\n" for p in PAGES) + f"""
## Project
- [Home]({base}/): what the skill does, how it works, FAQ
- [Source and install instructions]({REPO}): GitHub repository, MIT licence

## Official sources
- [YouTube channel monetization policies]({POLICY_SRC})
- [Appeal a YouTube Partner Program suspension or rejection]({APPEAL_SRC})
"""
(DOCS / "llms.txt").write_text(llms, encoding="utf-8", newline="\n")

# keep index.html in step with the base URL
idx = DOCS / "index.html"
text = idx.read_text(encoding="utf-8")
if old_base != base:
    text = text.replace(old_base, base)
    idx.write_text(text, encoding="utf-8", newline="\n")
BASE_FILE.write_text(base + "\n")
print(f"base = {base}")
print("wrote:", ", ".join(f"policy/{p['slug']}.html" for p in PAGES), "sitemap.xml robots.txt llms.txt")
