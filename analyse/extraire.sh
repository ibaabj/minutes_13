#!/usr/bin/env bash
# Minutes 13 — extraction des images des deux références (section 8.1). Usage : bash analyse/extraire.sh
# Dépose d'abord references/ref-documentaire.mp4 et references/ref-collage.mp4.
set -euo pipefail
cd "$(dirname "$0")/.."
for ref in documentaire collage; do
  src="references/ref-$ref.mp4"; out="analyse/$ref"
  [ -f "$src" ] || { echo "manquant : $src"; continue; }
  mkdir -p "$out/5ips" "$out/coupes" "$out/gros-plans"
  ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of default=nw=1 "$src" > "$out/infos.txt"
  # 5 images par seconde
  ffmpeg -v error -y -i "$src" -vf "fps=5,scale=960:-1" -q:v 3 "$out/5ips/%05d.jpg"
  # détection des coupes (seuil 0,3) -> liste des temps
  ffmpeg -hide_banner -i "$src" -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 \
    | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 > "$out/coupes.txt" || true
  fps=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of csv=p=0 "$src" | awk -F/ '{print $1/($2?$2:1)}')
  # 8 images autour de chaque coupe (4 avant, 4 après), image par image
  n=0; while read -r t; do n=$((n+1)); d=$(awk -v t="$t" -v f="$fps" 'BEGIN{s=t-4/f; if(s<0)s=0; print s}')
    ffmpeg -v error -y -ss "$d" -i "$src" -frames:v 8 -vf "scale=640:-1,tile=8x1" "$out/coupes/coupe-$(printf %03d $n).jpg"; done < "$out/coupes.txt"
  # gros plans sur la typo, le grain et le vignettage (centre, coin haut gauche, bord), toutes les 10 s
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$src"); i=0
  for t in $(awk -v d="$dur" 'BEGIN{for(x=2;x<d;x+=10)print x}'); do i=$((i+1))
    ffmpeg -v error -y -ss "$t" -i "$src" -frames:v 1 -vf "crop=iw/3:ih/3:iw/3:ih/3" "$out/gros-plans/centre-$i.png"
    ffmpeg -v error -y -ss "$t" -i "$src" -frames:v 1 -vf "crop=iw/4:ih/4:0:0" "$out/gros-plans/coin-$i.png"; done
  echo "$ref : $(ls $out/5ips | wc -l) images à 5 img/s, $(wc -l < $out/coupes.txt) coupes détectées"
done
