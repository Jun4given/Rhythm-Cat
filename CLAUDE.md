# Rhythm Cat — notes for Claude Code

A rhythm game for a 6-year-old on a Samsung Galaxy tablet (Chrome, landscape, touch). It's served from GitHub Pages as an installable offline app. Read `DESIGN.md` for all game rules and `CHANGELOG.md` for history.

## Files
- `index.html`: the whole game: canvas drawing, Web Audio, UI. The `const SONGS=[...]` line holds song data and charts; it is written by `tools/song-maker/build_songs.sh`.
- `songs/<id>-music.mp3`, `songs/<id>-voice.mp3`: audio stems, played in sync.
- `sw.js`: offline cache. `manifest.webmanifest` and `icons/`: install metadata. `fonts/`: local Fredoka.
- `tools/song-maker/`: makes new songs, or imports finished MP3s with `import_song.py` (see its README).
- Splitting the game into more files is fine if it stays readable. Every new file must be added to `FILES` in `sw.js`.

## Rules (always)
1. **Never lose her progress.** The save key stays `rhythmcat.v2`. New save fields get defaults when loading; never rename or remove fields. Saves from before any update must load correctly.
2. **Bump `VERSION` in `sw.js` on every change**, and add new assets to its file lists. Otherwise the installed app keeps showing the old version.
3. **Log every update in `CHANGELOG.md`** with version, date, and changes. Show the version in the grown-up settings.
4. **Keep `DESIGN.md` true.** If a rule changes, update it in the same commit.
5. **Ask before deciding** anything `DESIGN.md` doesn't cover.
6. **Content:** original music and art only. No copyrighted songs, characters, or brands. Kid-friendly; demons are silly, not scary. No ads, no purchases, no network calls beyond the game's own files.
7. **Kid UI:** pictures over words, tap targets at least 64 px, landscape only, no text she has to read to make progress. Grown-up features stay behind the 1.5 s gear hold.
8. **Performance:** cap canvas DPR at 2, pre-render static layers, no per-frame allocations in hot loops. It must run smoothly on a mid-range Galaxy tablet.

## Testing before every commit
- Use headless Chromium at 1280×800 with touch enabled and `--autoplay-policy=no-user-gesture-required`.
- Click through: title, town (joystick movement and entering buildings), concert hall, play a song with an automatic player that hits notes at the right times, results, every shop, and the house.
- Check for console errors.
- Check old-save loading: seed localStorage with a v2.0 save (fish, owned items, look) and confirm it all survives.
- Look at screenshots of each screen.

## Deploy
Commit to `main`. GitHub Pages serves the repo root.
