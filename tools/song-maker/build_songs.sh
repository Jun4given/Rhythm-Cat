#!/usr/bin/env bash
# Render songs, build charts, encode MP3s into ../../songs and update the SONGS data in ../../index.html.
# Usage: bash build_songs.sh            (all songs)
#        bash build_songs.sh pawsup neon (only these; charts are rebuilt for all)
set -e
cd "$(dirname "$0")"
python3 gen.py "$@"
python3 charts.py
for f in out/*-music.wav out/*-voice.wav; do
  b=$(basename "$f" .wav)
  ffmpeg -loglevel error -y -i "$f" -ac 1 -b:a 96k "../../songs/$b.mp3"
done
python3 - <<'PY'
import re
p='../../index.html'; s=open(p).read(); j=open('out/songs.json').read()
new, n = re.subn(r'const SONGS=\[.*?\];\n', lambda m: 'const SONGS='+j+';\n', s, count=1, flags=re.S)
assert n==1, 'SONGS line not found'
open(p,'w').write(new); print('index.html SONGS updated')
PY
echo "Now bump VERSION in sw.js and add any new song ids to its SONGS list."
