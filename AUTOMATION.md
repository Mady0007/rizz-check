# The full automation, end to end

| Step | How it was done | In this repo |
|---|---|---|
| 1. Brand research | Claude read rizz-com.vercel.app for tagline, colours and rules | - |
| 2. Script | Claude wrote the scenes | `episodes.json` |
| 3. Voice | Kokoro TTS, runs locally, free | `reel.py` |
| 4. Visuals and motion | Chat bubbles, score count-up, typing dots, hearts (Pillow) | `reel.py` |
| 5. Captions | Burned in, timed to each voice line | `reel.py` |
| 6. Music | Synthesized in code, no copyrighted audio (from the umbrella reel on) | `reel.py` |
| 7. Render | ffmpeg, 1080x1920 MP4 | `output/` |
| 8. Page setup | Claude in Chrome added the picture, bio and Business category; the owner signed up | `make_logo.py` |
| 9. Posting | Claude in Chrome uploaded each reel, set 9:16, added caption and AI label, shared | `CAPTIONS.md` |

## What is one command and what is not
`python3 reel.py <name>` does steps 3 to 7.
Posting (step 9) was done by an AI agent driving the browser, not by a script in this repo. There is no scheduled run.

Page: https://www.instagram.com/playrizz_app/

The first three reels (coffee-line, bookshop, gym) were rendered with an earlier version of `reel.py` without music or hearts; running it now gives the newer style.
