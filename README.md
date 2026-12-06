# Study in China — Promo Video Generator

The code that builds the Afghan Gustar "Study in China" promo video:
a 41.7-second vertical video (1080 x 1920) in Dari, with my own voice,
on-screen Dari text, and quiet motivational music under the voice.

The video: no advance payment, no TOEFL/IELTS — Bachelor, Master, PhD
plus a one-year Chinese language course, scholarship possible, full
admission processing from Kabul. End card has the office WhatsApp,
phone, address and email.

## How to build it

Requirements: `ffmpeg`, `python3`, Pillow, `pango-view`, and the
Noto Naskh Arabic Bold font (for v5 you also need `arabic_reshaper`
and `python-bidi`).

```bash
python3 render_overlays_v6.py   # renders the Dari text overlays (*_v6.png)
bash build-v6.sh                # builds output/afghan-gustar-china-short-30s-v6.mp4
```

To rebuild v5 instead:

```bash
python3 render_overlays_v5.py
bash build-v5.sh
```

## Versions

- **v5** — fixed the Persian letter dots with `arabic_reshaper` +
  `python-bidi`, and added the music bed under the voice.
- **v6 (current)** — all Persian text re-rendered with Pango in
  Noto Naskh Arabic Bold, so the three dots of پ are written the
  traditional way (two dots on top, one below). Same video, same
  timings, same voice and music as v5.

## Files

- `build-v5.sh`, `build-v6.sh` — ffmpeg build scripts (segments,
  captions, logo, music mix, final mp4).
- `render_overlays_v5.py`, `render_overlays_v6.py` — render the
  hook card, caption bars and end card as PNG overlays.
- `script-dari.txt` — the full Dari script the video follows.
- `seg2.mp4`, `seg3.mp4`, `seg5.mp4` — the video clips used as
  backgrounds (campus, Great Wall, study scenes).
- `hook_l1_*.png`, `bar_*_*.png`, `card_end_*.png` — pre-rendered
  overlays (rebuilt by the render scripts above).
- `logo_pill.png`, `logo_transparent.png` — Afghan Gustar logo.
- `voiceover-v4-behzad-clean.mp3` — the voiceover (my own recording,
  cleaned). Timings in the build scripts follow this recording, so
  if the voice changes, the timings need to change too.
- `music-alex-morgan-motivational-startup-promo-mix.mp3` — the music
  track (only the 10:33–11:14 window is used). `mixed-v5.mp3` is the
  finished voice + music mix reused by v6.
- `output/afghan-gustar-china-short-30s-v6.mp4` — the finished v6 video.

## Music credit

Music: "Motivational Startup Promo Mix" by Alex Morgan,
Free Music Archive, CC BY 4.0. If you publish the video, credit
"Music: Alex Morgan, Free Music Archive, CC BY 4.0" in the description.
