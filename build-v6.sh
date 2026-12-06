#!/bin/bash
# Build v6: Pango + Noto Naskh Arabic overlays (پ dots ∴, the expected
# traditional arrangement). ONLY the overlays change vs v5: same segments,
# same timings, same voice+music audio (reused bit-identical from v5).
# Segments: seg1 8.00 | seg2 8.50 | seg3 3.40 | seg5 4.60 | seg6 17.18 = 41.68s
# Overlays: *_v6.png (render_overlays_v6.py). Audio: extracted from v5.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/output/afghan-gustar-china-short-30s-v6.mp4"
cd "$DIR"
mkdir -p "$DIR/output"

# --- audio: the v5 voice+music mix, reused unchanged (mixed-v5.mp3) ---

# --- seg1: navy hook card, lines fade in at 0 / 2.2 / 5.76s (his phrase starts) ---
ffmpeg -y -v error -f lavfi -i color=c=0x01235D:s=1080x1920:r=30:d=8 \
  -loop 1 -t 8 -i hook_l1_v6.png -loop 1 -t 8 -i hook_l12_v6.png -loop 1 -t 8 -i hook_l123_v6.png \
  -filter_complex "[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[l1];[2:v]format=rgba,fade=t=in:st=2.2:d=0.4:alpha=1[l2];[3:v]format=rgba,fade=t=in:st=5.76:d=0.4:alpha=1[l3];[0:v][l1]overlay=0:0[a];[a][l2]overlay=0:0:enable='between(t,2.2,8)'[b];[b][l3]overlay=0:0:enable='between(t,5.76,8)',format=yuv420p[v]" \
  -map "[v]" -t 8 -r 30 seg1_v6.mp4

# --- helper: photo segment with new caption bar + logo pill ---
# $1=src $2=bar $3=out $4=video filter for the base $5=duration $6=bar fade-out start
photo_seg() {
  local src="$1" bar="$2" out="$3" vfilter="$4" dur="$5" fout="$6"
  ffmpeg -y -v error -i "$src" -loop 1 -t "$dur" -i "$bar" -loop 1 -t "$dur" -i logo_pill.png \
    -filter_complex "[0:v]${vfilter},fps=30[v0];[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=${fout}:d=0.4:alpha=1[bar];[2:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[pill];[v0][bar]overlay=0:0[p];[p][pill]overlay=0:0,format=yuv420p[v]" \
    -map "[v]" -t "$dur" -r 30 "$out"
}

# seg2: 8s -> 1.0625x = 8.5s (barely-noticeable slowdown, keeps motion)
photo_seg seg2.mp4 bar_levels_v6.png    seg2_v6.mp4 "setpts=1.0625*PTS,setpts=PTS-STARTPTS" 8.5 8.1
# seg3: trim 8s -> 3.4s
photo_seg seg3.mp4 bar_benefits1_v6.png seg3_v6.mp4 "trim=0:3.4,setpts=PTS-STARTPTS" 3.4 3.0
# seg5: 2.5s -> 1.3x = 3.25s + 1.35s freeze tail = 4.6s
photo_seg seg5.mp4 bar_urgent_v6.png    seg5_v6.mp4 "setpts=1.3*PTS,tpad=stop_duration=1.35:stop_mode=clone,setpts=PTS-STARTPTS" 4.6 4.2

# --- seg6: end card still, 17.18s ---
ffmpeg -y -v error -loop 1 -t 17.18 -i card_end_v6.png -vf "fps=30,format=yuv420p" -t 17.18 -r 30 seg6_v6.mp4

# --- concat + v5 audio (stream copy, identical mix) ---
printf "file '%s/seg1_v6.mp4'\nfile '%s/seg2_v6.mp4'\nfile '%s/seg3_v6.mp4'\nfile '%s/seg5_v6.mp4'\nfile '%s/seg6_v6.mp4'\n" "$DIR" "$DIR" "$DIR" "$DIR" "$DIR" > /tmp/concat-china-v6.txt
ffmpeg -y -v error -f concat -safe 0 -i /tmp/concat-china-v6.txt -i "$DIR/mixed-v5.mp3" \
  -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 \
  -c:a copy -t 41.68 -movflags +faststart "$OUT"
echo "wrote $OUT"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of default=noprint_wrappers=1 "$OUT"
for i in 1 2 3 5 6; do echo -n "seg${i}_v6: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "seg${i}_v6.mp4"; done
