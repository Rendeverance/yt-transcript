#!/usr/bin/env python3
#
#  YouTube Transcript Fetcher
#
#
#                                                                                   ,---,_          ,
#    Author: Rendeverance                                                           _>   `'-.  .--'/
#    First Created on: 27/06/2026                                              .--'` ._      `/   <_
#                                                                                >,-' ._'.. ..__ . ' '-.
#                                                                            .-'   .'`         `'.     '.
#                                                                             >   / >`-.     .-'< \ , '._\
#                                                                            /    ; '-._>   <_.-' ;  '._>
#                                                                           `>  ,/  /___\ /___\  \_  /
#                                                                            `.-|(|  \o_/  \o_/   |)|`
#                                                                                \;        \      ;/
#                                                                                  \  .-,   )-.  /
#                                                                                   /`  .'-'.  `\
#                                                                                  ;_.-`.___.'-.;
#
#      yt_transcript.py
#
#      Grabs the caption track of a YouTube video straight to a text file.
#      No video download and no API key needed. YouTube already has the
#      captions, this just fetches them.
#
#      Needs one package:  pip install youtube-transcript-api
#
#      Usage:
#          yt_transcript.py <url_or_id> [output_path]
#
#      Takes a full URL, a share link, a shorts/embed/live link or a bare
#      11-character video id. Output file has two blocks: the plain text in
#      one lump, then the same thing timestamped line by line. Default output
#      lands in ./transcripts/<video_id>.txt next to wherever you run it.
#
import sys, os, re


def extract_id(s):
    s = s.strip()
    m = re.search(r'(?:v=|youtu\.be/|/shorts/|/embed/|/live/)([A-Za-z0-9_-]{11})', s)
    if m:
        return m.group(1)
    if re.fullmatch(r'[A-Za-z0-9_-]{11}', s):
        return s
    m = re.search(r'([A-Za-z0-9_-]{11})', s)
    return m.group(1) if m else s


def fetch_snippets(video_id):
    from youtube_transcript_api import YouTubeTranscriptApi
    # v1.x of the package: instance .fetch()
    try:
        fetched = YouTubeTranscriptApi().fetch(video_id)
        return [(float(getattr(s, 'start', 0.0)), getattr(s, 'text', '')) for s in fetched]
    except Exception:
        pass
    # pre-1.0 fallback: classmethod .get_transcript()
    data = YouTubeTranscriptApi.get_transcript(video_id)
    return [(float(d.get('start', 0.0)), d.get('text', '')) for d in data]


def ts(sec):
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def main():
    if len(sys.argv) < 2:
        print("usage: yt_transcript.py <url_or_id> [output_path]")
        sys.exit(2)
    vid = extract_id(sys.argv[1])
    snippets = fetch_snippets(vid)
    plain = re.sub(r'\s+', ' ', " ".join(t.strip() for _, t in snippets if t and t.strip())).strip()
    timestamped = "\n".join(f"[{ts(st)}] {t.strip()}" for st, t in snippets if t and t.strip())
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join("transcripts", f"{vid}.txt")
    outdir = os.path.dirname(out)
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# YouTube transcript - {vid}\n# https://youtu.be/{vid}\n\n")
        f.write("## Plain text\n\n")
        f.write(plain + "\n\n")
        f.write("## Timestamped\n\n")
        f.write(timestamped + "\n")
    print("WROTE", out)
    print("words:", len(plain.split()))
    print("segments:", len(snippets))


if __name__ == "__main__":
    main()
