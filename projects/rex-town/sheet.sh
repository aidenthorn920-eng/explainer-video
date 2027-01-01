#!/bin/bash
# sheet.sh <out.png> <shot[:sec]>...   Small pictures of several moments side by side, drawn by 3 browsers at once.
o=$1; shift; d=$(mktemp -d); a=("$@"); n=${#a[@]}; for w in 0 1 2; do l=(); for ((i=w;i<n;i+=3)); do l+=("${a[i]}"); done; [ ${#l[@]} -gt 0 ] && timeout 100 node still.cjs $d .5 "${l[@]}" & done; wait
f=(); for q in "${a[@]}"; do f+=(-i "$d/${q/:/_}.png"); done; ffmpeg -v error -y "${f[@]}" -filter_complex "$(for ((i=0;i<n;i++)); do printf '[%d:v]scale=420:-1[v%d];' $i $i; done)$(for ((i=0;i<n;i++)); do printf '[v%d]' $i; done)hstack=inputs=$n" "$o"
