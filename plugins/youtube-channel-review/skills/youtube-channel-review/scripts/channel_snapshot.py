#!/usr/bin/env python3
"""Snapshot a YouTube channel's recent uploads and measure how alike they are.

Usage:
  python channel_snapshot.py "@handle" --videos 30 --transcripts 6 --out snapshot.json

Needs yt-dlp on PATH. Prints a short readable summary and writes the full JSON.
The numbers describe structure only; read the content before drawing conclusions.
"""
import argparse
import itertools
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter

STOP = {"the", "a", "an", "of", "to", "and", "in", "is", "for", "on", "this", "that", "you", "your"}


def run(cmd, timeout=240):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def yt(args):
    """Run yt-dlp, using node as the JS runtime when available (newer yt-dlp wants one)."""
    base = ["yt-dlp"]
    if shutil.which("node"):
        base += ["--js-runtimes", "node"]
    r = run(base + args)
    if r.returncode != 0 and "js-runtimes" in (r.stderr or ""):
        r = run(["yt-dlp"] + args)
    return r


def channel_url(arg):
    if arg.startswith("http"):
        url = arg.rstrip("/")
        # Keep an explicit tab such as /shorts, /videos or /streams; default to /videos.
        return url if url.endswith(("/videos", "/shorts", "/streams")) else url + "/videos"
    handle = arg if arg.startswith("@") else "@" + arg
    return f"https://www.youtube.com/{handle}/videos"


def list_videos(url, n):
    r = yt(["--flat-playlist", "-J", "--playlist-end", str(n), url])
    if r.returncode != 0 or not r.stdout.strip():
        sys.exit("Could not list videos: " + (r.stderr or "")[-400:])
    data = json.loads(r.stdout)
    vids = []
    for e in data.get("entries") or []:
        if not e or not e.get("id"):
            continue
        vids.append({
            "id": e["id"],
            "title": e.get("title") or "",
            "duration": e.get("duration"),
            "views": e.get("view_count"),
        })
    return data.get("channel") or data.get("title"), vids


def skeleton(title):
    t = re.sub(r"\d+", "#", title.lower())
    t = re.sub(r"[^\w#\s]", "", t)
    return " ".join(t.split())


def words(title):
    return re.findall(r"[a-z0-9']+", title.lower())


def title_metrics(vids):
    titles = [v["title"] for v in vids if v["title"]]
    if not titles:
        return {}
    skels = Counter(" ".join(skeleton(t).split()[:3]) for t in titles)
    openers = Counter(" ".join(words(t)[:2]) for t in titles)
    closers = Counter(" ".join(words(t)[-2:]) for t in titles)
    lens = [len(t) for t in titles]
    n = len(titles)
    top = lambda c: (c.most_common(1)[0][0], round(c.most_common(1)[0][1] / n, 2))
    return {
        "count": n,
        "most_common_first_three_words": top(skels),
        "most_common_first_two_words": top(openers),
        "most_common_last_two_words": top(closers),
        "title_length_mean": round(statistics.mean(lens), 1),
        "title_length_stdev": round(statistics.pstdev(lens), 1),
        "share_titles_with_number": round(sum(bool(re.search(r"\d", t)) for t in titles) / n, 2),
        "share_titles_with_question_mark": round(sum("?" in t for t in titles) / n, 2),
    }


def duration_metrics(vids):
    ds = [v["duration"] for v in vids if v.get("duration")]
    if len(ds) < 3:
        return {}
    med = statistics.median(ds)
    within = sum(abs(d - med) <= 0.10 * med for d in ds) / len(ds)
    return {
        "count": len(ds),
        "median_seconds": med,
        "min_seconds": min(ds),
        "max_seconds": max(ds),
        "share_within_10pct_of_median": round(within, 2),
        "coefficient_of_variation": round(statistics.pstdev(ds) / statistics.mean(ds), 2),
    }


def view_metrics(vids):
    vs = [v["views"] for v in vids if v.get("views")]
    if len(vs) < 3:
        return {}
    total = sum(vs)
    top = max(vs)
    return {
        "videos_with_views": len(vs),
        "top_video_share_of_views": round(top / total, 2),
        "median_views": statistics.median(vs),
    }


def vtt_to_text(path):
    out, prev = [], ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")):
                continue
            line = re.sub(r"<[^>]+>", "", line).strip()
            if line and line != prev:
                out.append(line)
                prev = line
    return " ".join(out)


def fetch_transcripts(vids, k, workdir):
    got = {}
    failed = []
    for v in vids[:k]:
        out = os.path.join(workdir, v["id"])
        r = yt(["--skip-download", "--write-auto-subs", "--sub-langs", "en.*,en",
                "--sub-format", "vtt", "-o", out + ".%(ext)s",
                "https://www.youtube.com/watch?v=" + v["id"]])
        files = [f for f in os.listdir(workdir) if f.startswith(v["id"]) and f.endswith(".vtt")]
        if files:
            got[v["id"]] = vtt_to_text(os.path.join(workdir, files[0]))
        else:
            failed.append(v["id"])
        time.sleep(1.5)  # be gentle: YouTube rate-limits caption requests
    return got, failed


def shingles(text, n=5):
    w = [x for x in re.findall(r"[a-z0-9']+", text.lower())]
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def transcript_metrics(texts, titles):
    if len(texts) < 2:
        return {"note": "fewer than 2 transcripts available, similarity not measured"}
    ids = list(texts)
    sets = {i: shingles(texts[i]) for i in ids}
    sims = []
    for a, b in itertools.combinations(ids, 2):
        u = len(sets[a] | sets[b])
        sims.append((len(sets[a] & sets[b]) / u if u else 0.0, a, b))
    openings = {i: " ".join(texts[i].split()[:12]) for i in ids}
    closings = {i: " ".join(texts[i].split()[-12:]) for i in ids}
    first_words = Counter(" ".join(texts[i].split()[:3]).lower() for i in ids)
    last_words = Counter(" ".join(texts[i].split()[-3:]).lower() for i in ids)
    return {
        "transcripts_compared": len(ids),
        "mean_5word_overlap": round(statistics.mean(s for s, _, _ in sims), 3),
        "max_5word_overlap": round(max(sims)[0], 3),
        "most_similar_pair": [max(sims)[1], max(sims)[2]],
        "most_common_opening_three_words": [first_words.most_common(1)[0][0],
                                            first_words.most_common(1)[0][1]],
        "most_common_closing_three_words": [last_words.most_common(1)[0][0],
                                            last_words.most_common(1)[0][1]],
        "openings": openings,
        "closings": closings,
        "words_per_video": {i: len(texts[i].split()) for i in ids},
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channel", help="@handle or channel URL")
    ap.add_argument("--videos", type=int, default=30)
    ap.add_argument("--transcripts", type=int, default=6, help="how many recent videos to compare scripts for (0 = skip)")
    ap.add_argument("--out", default="snapshot.json")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if not shutil.which("yt-dlp"):
        sys.exit("yt-dlp not found on PATH.")

    name, vids = list_videos(channel_url(a.channel), a.videos)
    snap = {
        "channel": name,
        "videos_listed": len(vids),
        "titles": title_metrics(vids),
        "durations": duration_metrics(vids),
        "views": view_metrics(vids),
        "videos": vids,
    }

    if a.transcripts:
        with tempfile.TemporaryDirectory() as wd:
            texts, failed = fetch_transcripts(vids, a.transcripts, wd)
        snap["transcripts"] = transcript_metrics(texts, {v["id"]: v["title"] for v in vids})
        snap["transcripts"]["failed_ids"] = failed

    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(snap, f, indent=2, ensure_ascii=False)

    print(f"Channel: {name}   videos listed: {len(vids)}")
    for key in ("titles", "durations", "views"):
        print(f"\n[{key}]")
        for k, v in snap[key].items():
            print(f"  {k}: {v}")
    if "transcripts" in snap:
        print("\n[transcripts]")
        for k, v in snap["transcripts"].items():
            if k in ("openings", "closings", "words_per_video"):
                continue
            print(f"  {k}: {v}")
    print(f"\nFull data written to {a.out}")


if __name__ == "__main__":
    main()
