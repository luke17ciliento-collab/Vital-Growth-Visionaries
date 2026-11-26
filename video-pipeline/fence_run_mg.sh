#!/bin/bash
# render and finish all four versions with motion graphics (mattes already exist)
cd "$(dirname "$0")/.."
for x in "A 0 A" "B 0.03 B" "C 0.05 C" "D 0.02 A"; do set -- $x
  HOOK=$1 PUNCH=$2 python3 -I code/fence.py render out/m_$1.mkv > out/render_$1.log 2>&1 || { echo "$1 render failed"; continue; }
  NOGRADE=1 NOCROP=1 bash code/ig_finish.sh out/m_$1.mkv out/VGV_Fence_Hook$1_v2_IG.mp4 $3 && echo "$1 ok" && rm out/m_$1.mkv
  HOOK=$1 python3 -I code/fence.py cover out/VGV_Fence_cover_$1.jpg >/dev/null 2>&1
done
echo ALL DONE
