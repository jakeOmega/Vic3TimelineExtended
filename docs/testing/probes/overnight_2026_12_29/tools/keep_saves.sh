#!/usr/bin/env bash
# keep_saves.sh <save games folder> <out folder> <years between copies>   (read-only on the game's folder; stop with its pid)
src=$1; out=$2; step=$3; mkdir -p "$out"; last=-9999
while sleep 45; do
  f=$(ls -t "$src"/autosave*.v3 2>/dev/null | head -1); [ -n "$f" ] || continue
  a=$(stat -c %s-%Y "$f"); sleep 5; [ "$a" = "$(stat -c %s-%Y "$f" 2>/dev/null)" ] || continue
  # a debug-mode save is plain text; its header holds game_date=
  d=$(head -c 4000 "$f" | grep -a -o -m1 'game_date=[0-9.]*' | cut -d= -f2); y=${d%%.*}; [ -n "$y" ] || continue
  if [ $((y - last)) -ge "$step" ] || [ "$y" -lt "$last" ]; then cp "$f" "$out/save_$d.v3" && last=$y && echo "$(date +%T) kept $d"; fi
done
