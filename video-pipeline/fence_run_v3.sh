#!/bin/bash
# fence trial variants that don't read as duplicates of the teal (D) version: own backdrop, caption style, speaker framing and speed
cd "$(dirname "$0")/.."
go(){ n=$1; tempo=$2; shift 2
  env "$@" HOOK=$n python3 -I code/fence.py render out/m_$n.mkv > out/render_$n.log 2>&1 || { echo "$n render failed"; return; }
  TEMPO=$tempo bash code/ig_finish.sh out/m_$n.mkv out/VGV_Fence_Hook${n}_v3_IG.mp4 T && echo "$n ok" && rm out/m_$n.mkv
  env "$@" HOOK=$n python3 -I code/fence.py cover out/VGV_Fence_cover_${n}_v3.jpg >/dev/null 2>&1; }
go A 1.03 BGLAYOUT=1x2 BGFILES=3,1 CAPCOL=255,70,70 PUNCH=0.03 SFXGAIN=0.85
go B 1.06 BGLAYOUT=1x1 BGFILES=5 MIRROR=1 CAPCOL=46,232,106 CAPFONT=/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad/fence/../fonts/Montserrat-700.ttf CAPY=1400 CAPSIZE=58 SFXGAIN=1.15
go C 1.09 BGLAYOUT=1x3 BGFILES=2,4,0 BASE=0.8 CAPFONT=/tmp/claude-0/-home-user-Vital-Growth-Visionaries/406d8539-2a61-5ed6-b0d0-ca539ffc1f09/scratchpad/fence/../fonts/Archivo.ttf CAPY=1500 CAPSIZE=54
echo ALL DONE
