#!/bin/bash
# wait for the main matte batch, matte the 4th hook, then render and finish all four versions
cd "$(dirname "$0")/.."
while pgrep -f "matte_all.py$" >/dev/null; do sleep 20; done
python3 -I code/matte_all.py H4 >> out/matte.log 2>&1
python3 -I code/matte_all.py >> out/matte.log 2>&1      # picks up anything unfinished
for x in "A 0 A" "B 0.03 B" "C 0.05 C" "D 0.02 A"; do set -- $x
  HOOK=$1 PUNCH=$2 python3 -I code/fence.py render out/m_$1.mkv > out/render_$1.log 2>&1 || { echo "$1 render failed"; continue; }
  ffmpeg -v error -y -i out/m_$1.mkv -c:v copy -af "acompressor=threshold=-22dB:ratio=3:attack=5:release=80:makeup=2" -c:a pcm_s16le out/m2_$1.mkv && rm out/m_$1.mkv
  NOGRADE=1 NOCROP=1 bash code/ig_finish.sh out/m2_$1.mkv out/VGV_Fence_Hook$1_FINAL_IG.mp4 $3 && echo "$1 ok"
  HOOK=$1 python3 -I code/fence.py cover out/VGV_Fence_cover_$1.jpg >/dev/null 2>&1
done
