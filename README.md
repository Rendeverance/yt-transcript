# yt-transcript

Grab the caption track of a YouTube video straight to a text file. No video download, no API key, no Whisper run. The captions already exist on YouTube's servers, this just fetches them.

**v1.0 - a simple, quick wrapper.** The heavy lifting is done by the excellent [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) package. This wraps it into a single-file tool with URL parsing and output formatted for the way I actually use transcripts: feeding them to LLMs.

## Why

If you work with AI, the transcript is usually what you want, not the video. The official YouTube Data API can't fetch captions for videos you don't own, and downloading audio to run Whisper on a video that *already has captions* is a sledgehammer. This gets you the text in about a second.

## Install

One dependency:

```
pip install youtube-transcript-api
```

## Usage

```
python yt_transcript.py <url_or_id> [output_path]
```

Accepts a full URL, a share link, a shorts/embed/live link, or a bare 11-character video id. Output defaults to `./transcripts/<video_id>.txt`.

The output file contains two blocks:

- **Plain text** - the whole transcript in one lump, ready to paste into an LLM context
- **Timestamped** - the same content line by line with `[hh:mm:ss]` markers, for finding your place in the video

## How it works

The underlying package makes the same requests your browser makes when you turn on captions. No official API is involved, which is why no key is needed. Worth knowing: that route is unofficial, and heavy automated use from datacenter IPs tends to get blocked by YouTube. For personal desktop use it just works.

## License

MIT
