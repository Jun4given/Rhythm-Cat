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

## Importing a finished song (MP3 from another music tool)
    pip install librosa audio-separator audioread onnxruntime
    python3 import_song.py song.mp3 --id golden --name "Golden Anthem" --color "#ffb800" --icon sun
- Splits vocals and music with the UVR-MDX-NET-Inst_HQ_3 model (downloads once from GitHub, about 2 minutes per song).
- Finds a steady tempo from the kick drum, with small per-window nudges. It prints `grid_jumps` so you can spot problems.
- Detects sung notes (onsets and pitch) and drum hits snapped to the grid, labels sections, and builds the charts.
- Writes `songs/<id>-music.mp3` and `songs/<id>-voice.mp3`, saves its analysis to `imported/<id>.json`, and adds the song to `index.html` before the boss song.
- Afterwards: add the id to `SONGS` in `sw.js`, bump `VERSION`, and add an icon to `ICON` in `index.html` if it's a new one.
- Songs must be original. Steady tempo works best.

## Importing a finished mix without splitting
    pip install librosa
    python3 import_mix.py            (all songs in mixes_def.py, or name ids to redo only those)
- For songs that should play as one file, `songs/<id>.mp3`. A miss then dips the whole song.
- Fits a constant beat grid, finds kicks, claps and sung notes in the mix, labels sections, and builds the charts.
- Saves its analysis to `imported/<id>.json` and adds or replaces the song in `index.html` before the boss song.
- Afterwards: add the id to `MIXES` in `sw.js`, bump `VERSION`, and add an icon to `ICON` if it's new.
