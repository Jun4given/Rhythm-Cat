# Changelog

Newest first. Every update gets an entry: version, date, what changed. Keep `VERSION` in `sw.js` in step.

## v3.6.1 — 2026-12-30
- On Christmas items she can't buy yet, the snowflake moved to the top right so it no longer covers the level number.

## v3.6.0 — 2026-12-29
- Over 90 new things to buy across every shop: new outfits (tutu, overalls, raincoat, pajamas, princess gown, hero suit), hats (flower crown, bunny ears, party hat, top hat, beanie, tiara), gear (guitar, paintbrush, balloon, umbrella, lollipop, tambourine), fur, patterns, eyes, headbands, tap effects, pets (hamster, kitten, turtle, penguin, fox, axolotl) and stages (Beach, Under the Sea, Rainbow Clouds).
- New slots: shoes in the Boutique and glasses in the Hat Shop.
- Colors: every outfit, shoe, hat, pair of glasses and gear item comes in 6 colors, picked with color dots in the shop. The first color comes with the item; extra colors cost a third of its price.
- Decorations in the Boutique: stars, hearts, stripes, dots and sparkles, printed on any outfit.
- New today: each shop has a star tab with 2 items at 20% off that change every day.
- Christmas items from Dec 1 to Jan 6: Santa hat, elf hat, reindeer antlers, Christmas sweater, Santa suit, elf outfit, snow boots, candy-cane staff, jingle bells, snowflake taps, reindeer and snowman pets, and a Snowy Village stage. Anything bought stays hers all year.
- Shop pictures no longer catch the cat mid-blink, so eye colors show in the Paint Salon.
- New save fields `cols`, `tint`, `deals` and `look.shoes`, `look.glasses`, `look.deco`, all with defaults; everything she owns keeps its original color. Save key is still `rhythmcat.v2`. New file `items.js`.

## v3.5.0 — 2026-12-29
- New town look, made in Blender: every building, tree, lamp and the fountain is a rendered 3D model, each shop with its own shape (a giant wizard hat for the Hat Shop, a dog-house Pet Shop, a clock tower on the Town Hall, a pink gem on the Sparkle Shop and more). New streets, crosswalks, lawn and plaza with lamp light, and a starry sky with a moon and a skyline.
- The town comes alive: twinkling stars, glowing windows, chasing marquee bulbs, a blinking radio antenna. Walking up to a door makes it glow and the building bounce, and the shopkeeper waves from the doorway.
- Gameplay, doors and save data are unchanged. The art lives in `town/` and is cached for offline play; the Blender script is `tools/town-art/town.py`.

## v3.4.0 — 2026-12-29
- Stars now come from notes hit: any Perfect, Great or Good counts. 3 stars at 80% of notes, 2 at 75%, 1 at 50%. Timing only changes the score.
- Perfect is a little easier: every difficulty's Perfect window is 15 ms wider.
- Timing check in the grown-up settings: shows whether her taps land early or late, with a Fix timing button.
- Stats hub for grown-ups (grown-up settings, then Stats): minutes per day, sessions, songs played and quit, difficulty picks, cat level over time, average stars, notes hit, timing, misses per lane, buildings visited, fish earned and spent, what she wears, boss fights, missions and chests, plus short suggestions. Saved on the tablet only.
- Favorites wall in her house: a podium of her most-played songs, her level, total stars and favorite building, in pictures.
- New save field `stats`; old saves start counting from this update. Save key is still `rhythmcat.v2`.

## v3.3.0 — 2026-12-29
- Three new songs in the Concert Hall and Radio Station: Stand Tall, Midnight Dancer and This Is My Sound. They play as one finished mix, so a miss dips the whole song instead of the singing. Charts come from the new `tools/song-maker/import_mix.py`.
- Every difficulty is one step easier and keeps its name: Hunter plays like the old Cat, Cat like the old Kitten, and Kitten is a new, sparser chart with wider timing and slower notes.
- Boss fight easier: half the boss health, and the fight uses the easier Hunter.
- The "3 stars on every Night City song" badge still needs only the first five songs.
- Saved stars, fish and items are kept (save key `rhythmcat.v2`).

## v3.2.0 — 2026-12-19
- Easier levels are slower and bigger. Notes fall in 3.0 s on Kitten (was 2.3) and 2.2 s on Cat (was 1.8); Hunter is unchanged at 1.45 s.
- Lanes take up 76% of the screen width on Kitten and 70% on Cat (Hunter stays at 64%), so tap areas are wider.
- Notes and paw pads are bigger on Kitten and Cat.

## v3.1.0 — 2026-12-19
- New song in the Concert Hall: **Golden Anthem** (128 BPM, about 85 s), made outside the game and imported. It sits before the boss song.
- New song importer `tools/song-maker/import_song.py`. It takes a finished MP3, splits vocals from music, finds the beat, detects sung notes and drum hits, and builds the Kitten, Cat and Hunter charts.
- Imported songs alternate drum notes between two lanes to keep the lanes balanced.
- Sun icon for the song tile.

## v3.0.1 — 2026-12-18
- Fix: installed apps could keep the old game after an update, because the update copied files from the browser's short-term cache. Updates now always download fresh files.
- The app reloads itself once when an update arrives (never during a song), so opening it once while online is enough.

## v3.0 — 2026-12-18 (Update 1: Night City)
- The menus are now a walkable Night City town with a floating joystick. Buildings: Concert Hall (songs, boss fight, Stage Designer), Town Hall (daily missions), Boutique, Hat Shop, Paint Salon, Gear Shop, Sparkle Shop, Pet Shop, Radio Station (daily remix) and Her House (sticker book, trophy shelf, outfit mirror).
- Boss fight: Final Boss Night on Hunter, with a boss health bar. First win gives the Shadow Wings outfit and the Boss Beaten badge.
- Cat levels and XP, with level-locked items and 20 fish per level-up.
- Pets that follow her in town and cheer during songs.
- Golden demons (+10 fish), a sticker book and 14 badges.
- Daily treasure chest at the fountain and 3 daily missions.
- Candy Lane gate (35 stars and a boss win); shows "coming soon" for now.
- Version number in the grown-up settings.
- Old saves keep everything and get catch-up XP from their best scores. Save key is still `rhythmcat.v2`.

## v2.1 — 2026-12-18
- Installable offline app: service worker (`sw.js`), web manifest, home-screen icons, local Fredoka fonts.
- Hosted on GitHub Pages.
- Added the project docs (`DESIGN.md`, `CHANGELOG.md`, `CLAUDE.md`) and the song maker (`tools/song-maker`).

## v2.0 — 2026-12-17
- 5 original K-pop-style songs with sung lyrics: Paws Up, Neon Claws, Moonlight Mission, Shadow Pop, Final Boss Night.
- Music and vocal stems. A miss cuts out the vocals.
- Kitten, Cat and Hunter difficulty.
- Perfect / Great / Good judging. Penalties for misses, stray taps and early hold releases. Combo multiplier up to x4. Dizzy cat for tap spamming.
- Fish currency and a cat shop: fur, patterns, eyes, headbands, hats, outfits, gear, tap effects and stages, with preview before buying.
- Results screen with stars, counts and fish earned.
- Save key `rhythmcat.v2`.

## v1.0 — 2026-12-17
- First version: 4 lanes with tap and hold notes, and music-box arrangements of public-domain tunes.
- Kitten and Cat levels, with no fail state.
