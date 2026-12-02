# usage: still.sh "t1,t2,..." outdir  -> outdir/sheet.jpg (run from film/)
T="$1"; O="$2"; rm -rf "$O"; node ../../../.agents/skills/motionmaxxing/scripts/render.mjs index.html --still "$T" "$O" >/dev/null 2>&1 || { echo render failed; exit 1; }
n=$(ls "$O"/still_*.png | wc -l); args=(); for f in $(ls "$O"/still_*.png | sort -t_ -k2 -g); do args+=(-i "$f"); done
L=""; for ((i=0;i<n;i++)); do L+="[$i]"; done
ffmpeg -v error -y "${args[@]}" -filter_complex "${L}hstack=inputs=$n,scale=$((n*270)):-1" "$O/sheet.jpg" && echo "$O/sheet.jpg"
