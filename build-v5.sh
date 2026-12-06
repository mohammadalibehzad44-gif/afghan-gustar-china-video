#!/bin/bash
# Build v5: FIXED Persian overlays (dots correct) + quiet motivational music
# under Behzad's own voice. Same segments/timings/voice as v4 (41.68s).
# Segments: seg1 8.00 | seg2 8.50 | seg3 3.40 | seg5 4.60 | seg6 17.18 = 41.68s
# Overlays: *_v5.png (arabic_reshaper + python-bidi + PIL Layout.BASIC).
# Music: "Motivational Startup Promo Mix" by Alex Morgan (Free Music Archive,
# CC BY 4.0), window 10:33-11:14.68 = track "Motivational Speech Background
# With Open Mix". Mixed ~24 dB below the voice + sidechain ducking.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/output/afghan-gustar-china-short-30s-v5.mp4"
cd "$DIR"
mkdir -p "$DIR/output"

# --- seg1: navy hook card, lines fade in at 0 / 2.2 / 5.76s (his phrase starts) ---
ffmpeg -y -v error -f lavfi -i color=c=0x01235D:s=1080x1920:r=30:d=8 \
  -loop 1 -t 8 -i hook_l1_v5.png -loop 1 -t 8 -i hook_l12_v5.png -loop 1 -t 8 -i hook_l123_v5.png \
  -filter_complex "[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1[l1];[2:v]format=rgba,fade=t=in:st=2.2:d=0.4:alpha=1[l2];[3:v]format=rgba,fade=t=in:st=5.76:d=0.4:alpha=1[l3];[0:v][l1]overlay=0:0[a];[a][l2]overlay=0:0:enable='between(t,2.2,8)'[b];[b][l3]overlay=0:0:enable='between(t,5.76,8)',format=yuv420p[v]" \
  -map "[v]" -t 8 -r 30 seg1_v5.mp4

# --- helper: photo segment with new caption bar + logo pill ---
# $1=src $2=bar $3=out $4=video filter for the base $5=duration $6=bar fade-out start
photo_seg() {
  local src="$1" bar="$2" out="$3" vfilter="$4" dur="$5" fout="$6"
  ffmpeg -y -v error -i "$src" -loop 1 -t "$dur" -i "$bar" -loop 1 -t "$dur" -i logo_pill.png \
    -filter_complex "[0:v]${vfilter},fps=30[v0];[1:v]format=rgba,fade=t=in:st=0:d=0.4:alpha=1,fade=t=out:st=${fout}:d=0.4:alpha=1[bar];[2:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1[pill];[v0][bar]overlay=0:0[p];[p][pill]overlay=0:0,format=yuv420p[v]" \
    -map "[v]" -t "$dur" -r 30 "$out"
}

# seg2: 8s -> 1.0625x = 8.5s (barely-noticeable slowdown, keeps motion)
photo_seg seg2.mp4 bar_levels_v5.png    seg2_v5.mp4 "setpts=1.0625*PTS,setpts=PTS-STARTPTS" 8.5 8.1
# seg3: trim 8s -> 3.4s
photo_seg seg3.mp4 bar_benefits1_v5.png seg3_v5.mp4 "trim=0:3.4,setpts=PTS-STARTPTS" 3.4 3.0
# seg5: 2.5s -> 1.3x = 3.25s + 1.35s freeze tail = 4.6s
photo_seg seg5.mp4 bar_urgent_v5.png    seg5_v5.mp4 "setpts=1.3*PTS,tpad=stop_duration=1.35:stop_mode=clone,setpts=PTS-STARTPTS" 4.6 4.2

# --- seg6: end card still, 17.18s ---
ffmpeg -y -v error -loop 1 -t 17.18 -i card_end_v5.png -vf "fps=30,format=yuv420p" -t 17.18 -r 30 seg6_v5.mp4

# --- mix: voice (dominant) + quiet music bed with sidechain ducking ---
# Voice mean -26.2 dB, music window mean -11.2 dB -> volume 0.012 (-38.4 dB)
# puts the bed ~24 dB below the voice; sidechain dips it ~7 dB more under speech.
# TWO-STEP mix (single-graph amix mis-scaled the levels in testing):
#  1. duck the bed under the voice -> ducked-bed.mp3 (mean ~-58 dB)
#  2. pan the MONO voice to stereo first (otherwise amix drops it 3 dB),
#     then amix with normalize=0 so the voice keeps its exact level.
ffmpeg -y -v error -ss 633 -t 41.68 -i music-alex-morgan-motivational-startup-promo-mix.mp3 \
  -i voiceover-v4-behzad-clean.mp3 \
  -filter_complex "[0:a]aresample=48000,afade=t=in:st=0:d=1,afade=t=out:st=39.68:d=2,volume=0.012[mus];[1:a]aresample=48000[vox];[mus][vox]sidechaincompress=threshold=0.02:ratio=6:attack=50:release=400:makeup=1[ducked]" \
  -map "[ducked]" -c:a libmp3lame -b:a 128k -t 41.68 ducked-bed.mp3
ffmpeg -y -v error -i ducked-bed.mp3 -i voiceover-v4-behzad-clean.mp3 \
  -filter_complex "[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vox];[0:a][vox]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95:level=false,aresample=48000[a]" \
  -map "[a]" -c:a libmp3lame -b:a 128k -t 41.68 mixed-v5.mp3

# --- concat + mixed audio ---
printf "file '%s/seg1_v5.mp4'\nfile '%s/seg2_v5.mp4'\nfile '%s/seg3_v5.mp4'\nfile '%s/seg5_v5.mp4'\nfile '%s/seg6_v5.mp4'\n" "$DIR" "$DIR" "$DIR" "$DIR" "$DIR" > /tmp/concat-china-v5.txt
ffmpeg -y -v error -f concat -safe 0 -i /tmp/concat-china-v5.txt -i mixed-v5.mp3 \
  -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 128k -ar 48000 -t 41.68 -movflags +faststart "$OUT"
echo "wrote $OUT"
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height -of default=noprint_wrappers=1 "$OUT"
for i in 1 2 3 5 6; do echo -n "seg${i}_v5: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "seg${i}_v5.mp4"; done
