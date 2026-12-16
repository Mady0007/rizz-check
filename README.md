# Rizz Check
One command makes a 9:16 reel for [@playrizz_app](https://www.instagram.com/playrizz_app/), the page for [Rizz.com](https://rizz-com.vercel.app), a text-only charm game (18+).
Niche: adults who want to text with more confidence and kindness.

## Run
Needs Python 3 and ffmpeg.

    pip install -r requirements.txt
    mkdir models && cd models
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
    curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
    cd .. && python3 reel.py rain        # -> output/rain.mp4

## Pipeline
Topic -> script -> voice (Kokoro, local) -> visuals (Pillow) -> burned-in captions -> synthesized music -> ffmpeg.
`rain`, `coffee-line`, `bookshop`, `gym` use pre-written scripts. Any other topic asks Claude Code (`claude -p`) to write one (needs Claude Code signed in; not yet tested).
Posting to Instagram is a separate step, not part of the command.

## More
- [AUTOMATION.md](AUTOMATION.md): every step, including posting
- [CAPTIONS.md](CAPTIONS.md): captions for all five reels
- Scripted episodes also include `lastseat`.
