#!/usr/bin/env bash
# speed.sh <in> <out> [speed]   Play a voice faster with the pitch rising too. Default 1.12, the user's choice.
set -euo pipefail
[ $# -ge 2 ] || { echo "usage: speed.sh <in> <out> [speed]" >&2; exit 1; }
ffmpeg -v error -y -i "$1" -af "aresample=48000,asetrate=48000*${3:-1.12},aresample=48000" -ar 48000 "$2"
