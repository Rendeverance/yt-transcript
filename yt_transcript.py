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
#      Grabs the caption track of a YouTube video straight to text.
#      No video download and no API key needed. YouTube already has the
#      captions, this just fetches them.
#
#      Needs one package:  pip install youtube-transcript-api
#
#      Usage:
#          yt-transcript <url_or_id> [-o PATH] [--plain|--timestamps]
#          python yt_transcript.py <url_or_id> ...        (same thing, no install)
#
#      Takes a full URL, a share link, a shorts/embed/live link or a bare
#      11-character video id. Writes ./transcripts/<video_id>.txt by default.
#      Use -o - to send it to stdout instead, which is how you pipe it into
#      something else. Default output is the transcript text on its own,
#      because that is what goes into a context window. --timestamps gives
#      it [hh:mm:ss] line by line instead.
#
import sys, os, re, argparse

__version__ = "1.1.0"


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


def build_parser():
    p = argparse.ArgumentParser(
        prog="yt-transcript",
        description="Fetch a YouTube video's caption track as text. No API key needed.",
        epilog="Use -o - to write to stdout, which is the usual way to pipe a transcript "
               "into something else.",
    )
    p.add_argument("video", metavar="URL_OR_ID",
                   help="video URL, share link, shorts/embed/live link, or bare 11-character id")
    p.add_argument("-o", "--output", metavar="PATH",
                   help="output file, or - for stdout (default: transcripts/<video_id>.txt)")
    fmt = p.add_mutually_exclusive_group()
    fmt.add_argument("--plain", action="store_const", const="plain", dest="fmt",
                     help="transcript text only, no timestamps (default)")
    fmt.add_argument("--timestamps", action="store_const", const="timestamps", dest="fmt",
                     help="one line per segment, prefixed [hh:mm:ss]")
    p.set_defaults(fmt="plain")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def render(vid, snippets, fmt, header):
    plain = re.sub(r'\s+', ' ', " ".join(t.strip() for _, t in snippets if t and t.strip())).strip()
    stamped = "\n".join(f"[{ts(st)}] {t.strip()}" for st, t in snippets if t and t.strip())
    parts = []
    if header:
        parts.append(f"# YouTube transcript - {vid}\n# https://youtu.be/{vid}\n")
    parts.append((stamped if fmt == "timestamps" else plain) + "\n")
    return "\n".join(parts), plain


def main():
    args = build_parser().parse_args()
    vid = extract_id(args.video)
    snippets = fetch_snippets(vid)
    out = args.output or os.path.join("transcripts", f"{vid}.txt")
    to_stdout = out == "-"
    text, plain = render(vid, snippets, args.fmt, header=not to_stdout)
    if to_stdout:
        # stdout is cp1252 on a default Windows console, which kills any
        # transcript that isn't English. Force UTF-8 where we can.
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
        sys.stdout.write(text)
        # counts go to stderr so they never end up in the pipe
        print(f"segments: {len(snippets)}  words: {len(plain.split())}", file=sys.stderr)
        return
    outdir = os.path.dirname(out)
    if outdir:
        os.makedirs(outdir, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print("WROTE", out)
    print("words:", len(plain.split()))
    print("segments:", len(snippets))


if __name__ == "__main__":
    main()
