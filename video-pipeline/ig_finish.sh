#!/bin/bash
# ig_finish.sh <master.mp4> <out.mp4> <A|B|C>
# Instagram upload file: H.264 High@4.2, BT.709 tagged (tv range), 30 fps CFR, 1 s GOP, ~16 Mbps VBV-capped, AAC 320k, faststart,
# light sharpen. Trial variants so the 3 hooks don't read as duplicates (owner's rule 2026-11-09):
#   A = as cut   B = 1.05x speed (pitch kept), +3% brightness, 3% punch-in   C = 1.08x speed, warmer, 5% punch-in, first 0.15 s trimmed
# NOCROP=1: the punch-in was already applied to the footage in the edit (text overlays stay inside Instagram's safe area).
M=$1; D=$2; V=${3:-A}
case $V in
  A) VF="null"; AF="anull"; SS=0 ;;
  B) VF="setpts=PTS/1.05,crop=iw*0.97:ih*0.97,scale=1080:1920:flags=lanczos,eq=brightness=0.012"; AF="atempo=1.05"; SS=0 ;;
  T) VF="setpts=PTS/${TEMPO:-1.03}"; AF="atempo=${TEMPO:-1.03}"; SS=0 ;;      # any speed, nothing else (the edit already made the variant different)
  C) VF="setpts=PTS/1.08,crop=iw*0.95:ih*0.95,scale=1080:1920:flags=lanczos,colorbalance=rs=0.03:bs=-0.03"; AF="atempo=1.08"; SS=0.15 ;;
esac
# NOGRADE=1: keep the variant's speed and punch-in but skip its brightness/warmth change (owner asked for no colour grade).
[ "${NOGRADE:-0}" = 1 ] && VF=$(echo "$VF" | sed -E 's/,eq=brightness=[0-9.]+//; s/,colorbalance=[^,]*//')
[ "${NOCROP:-0}" = 1 ] && VF=$(echo "$VF" | sed -E 's/,crop=iw\*0\.9[57]:ih\*0\.9[57],scale=1080:1920:flags=lanczos//')
ffmpeg -v error -y -ss $SS -i "$M" -vf "$VF,unsharp=5:5:0.35:5:5:0,fps=30,format=yuv420p" -af "$AF$( [ "${NOLOUD:-0}" = 1 ] || echo ,loudnorm=I=-14:TP=-1.0:LRA=9)" \
  -c:v libx264 -preset slow -profile:v high -level:v 4.2 -crf 13 -maxrate 20M -bufsize 30M -g 30 -keyint_min 30 -sc_threshold 0 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart "$D" < /dev/null
