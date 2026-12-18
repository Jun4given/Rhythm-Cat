# Song maker

Makes the original songs: synth backing track, sung vocals, and the note charts.

## Setup (Linux)
    sudo apt-get install -y espeak-ng mbrola mbrola-us1 ffmpeg
    pip install pyworld soundfile scipy numpy

## Files
- `songs_def.py`: every song: name, tempo, key, chord progression, structure, and each lyric line with its melody.
  Melody format: `offset:beats` where offset = semitones above the song's tonic; `r` = rest.
  Example: `'7:1 7:.5 5:.5 3:1'`. A line's syllables are matched to notes automatically; if the
  voice splits a word into a different number of syllables, the script prints `fit ...` and adjusts.
- `gen.py`: renders each song to `out/<id>-music.wav`, `out/<id>-voice.wav` and `out/<id>-events.json`.
  Voice: espeak-ng phonemes -> MBROLA us1 voice with pitch glides and vibrato -> WORLD vocoder smoothing,
  a harmony a third above in choruses, doubling, echo and reverb.
- `charts.py`: builds Kitten / Cat / Hunter charts from the events into `out/songs.json`.
- `build_songs.sh`: runs everything, writes MP3s into `/songs`, and updates `const SONGS=` in `/index.html`.

## Rules
- Original lyrics and melodies only. Public-domain melodies are fine; nothing from movies, TV, or the radio.
- Keep sung notes between about C4 and D5 (MBROLA us1 sounds best there).
- Long silences are split into 8-second chunks (MBROLA fails on phonemes over ~32 s).
- Each song: ~65–90 s. Structure: intro 4, verse 8, pre 4, chorus 8, drop 4, chorus 8, outro 2 bars.
- Rendering one song takes ~30 s.
