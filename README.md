# ASCII YouTube Player 📺➡️🔤

Ever looked at a YouTube video and thought, "you know what this needs? Fewer pixels and more `#`, `.`, and `\`"? No? Well, too bad, because now you can turn *any* YouTube video into a squinting, low-res, oddly hypnotic wall of text anyway.

This is a desktop app that streams a YouTube video directly (no downloading, we're not savages) and renders it live as ASCII art, frame by frame, right in a window. It even has a dark mode, for when your terminal-brain wants terminal-vibes.

## 🎬 Live demo

> **TODO:** paste your screen recording link here!
> `[Watch the demo](PASTE_YOUR_LINK_HERE)`

## ✨ Features

- 🔗 Paste any YouTube link and watch it, ASCII-ified, no download required
- 📼 Still supports local `.mp4` files too, because we're not monsters
- 🌗 Light and dark theme
- ⏳ Streams and processes frames in the background — you don't have to stare at a frozen window praying it isn't broken
- 🎚️ Scrub through the video with a slider once it's buffered
- 🐢 Runs at whatever speed your CPU can turn pixels into punctuation (results may vary)

## 🧠 How it works, roughly

1. You paste a YouTube URL.
2. [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) quietly interrogates YouTube and hands back a direct, no-download-needed video stream URL (closest available resolution to 480p — no point grabbing 4K just to shrink it down to 180×101 characters).
3. `cv2.VideoCapture` opens that stream URL directly, like it's just another video file (it has no idea it's being deceived).
4. Each frame gets grayscaled, blurred (twice, for edge detection via difference-of-Gaussians), thresholded, and mapped to a character — either an edge character (`-`, `/`, `|`, `\`) based on gradient direction, or a luminance character from a shading ramp, depending on how "edgy" that pixel looks.
5. Frames stream into the UI on a background thread as they're ready, so playback can start after a few seconds of buffering instead of after the *entire* video is processed.
6. You watch Rick Astley never give you up, now rendered entirely in `■`, `#`, `\`, and disappointment.

## 🛠️ Requirements

- Python ≥ 3.12
- [`uv`](https://docs.astral.sh/uv/)
- An internet connection (for YouTube mode — local files work offline)

## 🚀 Installation

```bash
git clone <your-repo-url>
cd ascii-youtube
uv sync
```

## ▶️ Usage

```bash
uv run ascii-youtube
```

Flags:
- `-t=B` or `--theme=B` — dark theme (default is white/light)
- `-log=info` or `-log=DEBUG` — adjust log verbosity

Then in the app:
- Click **"Choose a video!"** to pick a local `.mp4` file, or
- Click **"Paste YouTube link"**, drop in a URL, and wait for it to buffer

## 🙏 Credits

This project builds on top of the original [ASCII-video-player](https://github.com/maxolivera/ASCII-video-player) by [maxolivera](https://github.com/maxolivera), which handled local `.mp4` ASCII playback beautifully. This fork adapts it into a `uv`-managed package and bolts on direct YouTube streaming via `yt-dlp`, plus background-threaded processing so the UI doesn't freeze into an ASCII-art tombstone while it works.

## ⚠️ Disclaimer

YouTube's stream URLs and formats change without warning, and this depends on `yt-dlp` keeping up with them. If extraction breaks, it's probably not this code's fault — go check for a `yt-dlp` update first.