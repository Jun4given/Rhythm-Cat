# Rhythm Cat — Design

Single source of truth for how the game works. Update this file whenever a rule changes.

## Who and where
- Player: a 6-year-old girl. She loves the music and customizing her cat.
- Device: Samsung Galaxy tablet, Chrome, landscape, touch only. Installed from GitHub Pages as an offline app.
- No ads, no real money, no accounts, nothing leaves the device. Silly-cute, never scary.

## Current game (v3.x)

### Songs (Night City)
Nine original songs with sung lyrics. Five were made with `tools/song-maker` (see `songs_def.py`); the rest were made outside the game and imported.

| id | Name | BPM | Notes |
|---|---|---|---|
| pawsup | Paws Up | 112 | starter |
| neon | Neon Claws | 128 | dance |
| moon | Moonlight Mission | 96 | slow, long holds |
| shadow | Shadow Pop | 120 | rap verse |
| golden | Golden Anthem | 128 | imported with stems (v3.1.0) |
| standtall | Stand Tall | 138 | finished mix (v3.3.0) |
| dancer | Midnight Dancer | 117 | finished mix (v3.3.0) |
| mysound | This Is My Sound | 148 | finished mix (v3.3.0), the longest (2 min) |
| boss | Final Boss Night | 136 | hardest; the Night City boss fight (Hunter only). Plays as a normal song only in Remix |

Songs come two ways: made by `tools/song-maker` (synth + sung vocals), or imported from a finished MP3 with `tools/song-maker/import_song.py`. That script splits vocals from music, finds the beat grid, detects sung notes and drum hits, and builds the charts. Finished mixes can also be added without splitting, with `tools/song-maker/import_mix.py` (songs listed in `mixes_def.py`).

Most songs have two MP3 stems: `songs/<id>-music.mp3` and `songs/<id>-voice.mp3`, played in sync. Finished mixes are one file, `songs/<id>.mp3`, marked `"mix":1` in the song data. Imported songs sit before the boss song in the Concert Hall and Radio Station.

### Play
- 4 lanes. Cartoon shadow demons fall to paw pads at the hit line. Tap notes and hold notes (glowing beams).
- A touch anywhere in a lane counts. Touches in the side margins count for the nearest lane.
- Notes come from sung syllables, the drop's lead synth, and kicks and claps.

### Difficulty

| | Perfect | Great | Good | Penalty multiplier | Fall time | Lane area | Note and pad size |
|---|---|---|---|---|---|---|---|
| Kitten | ±105 ms | ±150 ms | ±220 ms | 0.2 | 3.4 s | 76% of width | biggest |
| Cat | ±85 ms | ±120 ms | ±180 ms | 0.5 | 3.0 s | 76% | big |
| Hunter | ±65 ms | ±90 ms | ±140 ms | 1 | 2.2 s | 70% | medium |

The whole lane is the tap area, so wider lanes mean bigger targets. Longer fall times also spread the notes further apart on screen.

Since v3.3.0 every difficulty plays one step easier and keeps its name: Hunter plays the song's built Cat chart with the old Cat settings, Cat plays the built Kitten chart with the old Kitten settings, and Kitten plays the built Kitten chart thinned to at least 1 s between notes. No difficulty has chords now. Stars earned before are kept.

### Scoring
- Perfect +100, Great +70, Good +40. These are multiplied by the combo multiplier.
- Miss −50 and stray tap −25. Letting go of a hold early is −25. Penalties are scaled by the difficulty's penalty multiplier.
- Finishing a hold gives +50 × the combo multiplier.
- Combo multiplier: x2 at a combo of 10, x3 at 25, x4 at 50. A miss, a stray tap, or an early release resets the combo.
- A miss ducks the vocal stem to 15% for about 0.45 s, so the singing cuts out. On a finished mix (no vocal stem) a miss dips the whole song to 40% instead.
- Dizzy cat: 4 stray taps within 2 s lock the lanes for 1 s while the cat spins.
- The score never goes below 0.
- Stars come from the share of notes hit, where a Perfect, Great or Good all count as a hit (since v3.4.0): 3 stars at ≥ 80%, 2 at ≥ 75%, 1 at ≥ 50%, otherwise 0. Timing quality and stray taps only change the score.
- Perfect windows are 15 ms wider than in v3.3.0 (see the difficulty table).
- Fish earned = round(score / 400) + 15·stars, plus 30 for the first time she gets at least 1 star on that song and difficulty. Fish never decrease except when she buys something.

### Shop items (current)
Items marked 🎄 are Christmas items (see below).
- Fur: cream 0, orange 50, gray 50, pink 50, lavender 60, mint 80, gold 120, black (Midnight) 150, sky blue 80, peach 80, galaxy 250, rainbow 300.
- Pattern: none 0, stripes 150, tuxedo 150, spots 150, calico 200, tabby 150, hearts 200, stars 200.
- Eyes: violet 0, blue 50, green 50, amber 80, hearts 150, star 150, sparkle 180.
- Headband: pink 0, cyan 50, gold 50, purple 50, rainbow 200, green 50, white 50, polka dot 120.
- Hat: none 0, bow 120, headphones 180, witch 200, ninja mask 220, crown 250, flower crown 200, bunny ears 180, party hat 150, top hat 250, beanie 150, tiara 300, 🎄 Santa hat 200, 🎄 elf hat 200, 🎄 reindeer antlers 250.
- Glasses (since v3.6.0): none 0, sunglasses 150, round 150, heart 200, star 220.
- Outfit: none 0, cape 300, hoodie 300, armor 450, tutu 350, overalls 300, raincoat 350, pajamas 300, princess gown 600, hero suit 500, 🎄 Christmas sweater 400, 🎄 Santa suit 500, 🎄 elf outfit 450.
- Shoes (since v3.6.0): none 0, sneakers 150, rain boots 180, ballet slippers 200, light-up shoes 300, roller skates 300, 🎄 snow boots 200.
- Decorations (since v3.6.0): none 0, stripes 100, dots 100, stars 120, hearts 120, sparkles 150. A decoration is a pattern printed on whatever outfit she wears; bought once, it works on every outfit. With no outfit it shows nothing (the shop previews it on a hoodie).
- Gear: none 0, star wand 400, magic mic 450, sparkle sword 500, guitar 600, paintbrush 400, balloon 400, umbrella 450, lollipop 400, tambourine 500, 🎄 candy-cane staff 500, 🎄 jingle bells 450.
- Tap effects: stars 0, hearts 200, fish 250, rainbow 300, bubbles 250, music notes 250, flowers 300, confetti 300, butterflies 350, 🎄 snowflakes 300.
- Stages (song backgrounds): Night City 0, Candy Land 600, Space 700, Spooky Castle 800, Beach 700, Under the Sea 800, Rainbow Clouds 900, 🎄 Snowy Village 800.
- Pets: none 0, bunny 300, puppy 350, owl 450, slime buddy 500, baby dragon 700, unicorn 900, hamster 400, kitten 500, turtle 550, penguin 650, fox 800, axolotl 1000, 🎄 reindeer 750, 🎄 snowman 600. One pet at a time.
- Shadow Wings (outfit): not for sale. Shown in the Boutique with a boss lock; free to wear after her first boss win.
- Level locks (a lock with the level number; only for buying, never for things she owns): cape 3, hoodie 3, armor 6, star wand 4, magic mic 5, sparkle sword 7, Candy Land 5, Space 8, Spooky Castle 10, Beach 4, Under the Sea 7, Rainbow Clouds 12, Snowy Village 3, bunny 2, puppy 3, owl 5, slime buddy 7, baby dragon 10, unicorn 12, hamster 2, kitten 4, turtle 6, penguin 8, fox 11, axolotl 14, snowman 2, reindeer 3. Everything else is unlocked.
- She can preview any item on the cat before buying it, locked ones included.

### Colors (since v3.6.0)
- Every outfit (Shadow Wings included), shoe, hat, pair of glasses and gear item comes in 6 colors: its original color plus 5 more, shown as 64 px color dots at the top left of the shop when she looks at the item. The color sets are in `ITEMPAL` in `items.js`.
- Buying an item buys it in the color she has picked (the original color if she picked none). Each extra color for an item she owns costs a third of the item's price, rounded to 10, at least 40 fish. Owned colors are free to switch; an unowned color shows a small fish on its dot.
- Items she owned before v3.6.0, got from a chest or got for free own their original color.
- Extra colors count as fish spent in the stats, but not as items bought (for the Shopaholic badge).
- Fur, patterns, eyes, headbands, tap effects, stages and pets have no color dots (their colors are separate items).
- The mirror in her house shows only the colors she owns.

### New today (since v3.6.0)
- Each shop (not the house mirror) has a sparkly star tab, first in the tab row, with 2 items at 20% off (rounded to 10). The 2 are picked per shop and per local day from items she can buy now: not owned, not level-locked, not the boss item, and Christmas items only in season. They are stored for the day, so buying one does not bring a new one; the tab disappears when nothing is left to pick.
- Shops still open on their full item list; there a deal shows the old price struck out, a pink frame and a star.

### Christmas items (since v3.6.0)
- In season from Dec 1 to Jan 6 (tablet's local date), every year. In season they are listed first in their tab, with a red-and-green tile and a snowflake.
- Out of season they are hidden unless she owns them. Anything she bought stays hers and wearable all year.
- The daily chest never gives a Christmas item.

### Grown-up settings
Opened by holding the gear for 1.5 s (in town, and in the Concert Hall and Radio Station song lists). Contains volume, a timing offset (±300 ms), a 12-click tap test, a timing check (the median early/late of her last 40–300 hits, shown when there are at least 40; when it is 15 ms or more off, a Fix timing button adds it to the offset and starts measuring again), a Stats button (the stats hub below), a two-tap reset of all progress (stars, fish, levels, stickers, badges, missions, everything bought), and the version number.

### Save data
Stored in localStorage under the key `rhythmcat.v2`: `{fish, best:{song:{diff:{stars,score}}}, owned:["cat:id"], look:{fur,pattern,eyes,band,hat,outfit,gear,fx,stage,pet}, vol, offset}`.
Added in Update 1 (v3.0), each with a default: `xp` (total), `lvl` (highest level already paid out), `bought` (items bought with fish), `pops:{l0,l1,l2,l3,golden,boss}` (sticker counts), `badges:[id]`, `chestDay` (local date of the last chest), `mis:{day,on,list:[{id,prog,reward,claimed}]}`, `remixBest:{song:{diff:{stars,score}}}`, `bossWins`, and `look.pet` (default `none`).
Added in v3.4.0, with a default: `stats:{seen, since, songs:{id:{rx, kitten|cat|hunter:{p,f,q,h,t,s}}}, days:{YYYY-MM-DD:{sec,ses,pl,d:[k,c,h],sf,sp,lv,st}} (last 60 days), bld:{id:{n,sec}}, lane:{h:[4],m:[4]}, tim:[ms] (last 300 hits), fin, fout, wear:{"cat:id":plays}, boss:{t,w}, mis, chest, retry, dizzy, quit}`.
A save from before Update 1 gets catch-up XP from its best scores (round(score/100) + 25·stars per song and difficulty), with no level-up fish for those levels, and `bought` starts at the number of items it owns.
Added in v3.6.0, with a default: `look.shoes`, `look.glasses`, `look.deco` (each `none`), `cols:["cat:id:color"]` (colors bought; an owned item with no entry here owns its original color `base`), `tint:{cat:{id:color}}` (the color each item is worn in; missing = `base`), `deals:{day, picks:{building:["cat:id"]}}` (today's New today picks).
New fields must be added with defaults. Never rename or remove fields.

---

## Open-world plan

The menus become a town the cat walks around in.

### Town (Update 1)
- Top-down 2D town. The camera follows the cat.
- Look (v3.5): the streets, buildings, trees, lamps and fountain are 3D models rendered in Blender (`tools/town-art/`), seen from the front and a little above, under a starry night sky with a crescent moon and a far-off skyline. Each shop has its own shape: Boutique with a bow and dresses in the windows, Hat Shop under a giant wizard hat, Concert Hall with columns, a bulb marquee and a star sign, Paint Salon with an icing roof and a paint palette, Gear Shop with a saw-tooth roof and a wand, her house with a heart and flower boxes, Pet Shop shaped like a big dog-house, Town Hall with a clock tower, Sparkle Shop with a pink gem, Radio Station with an antenna. Each door keeps its round picture sign. If the art files fail to load, the town draws itself the old flat way.
- Town animations: stars twinkle, windows glow, the Concert Hall bulbs chase, the radio antenna blinks, the fountain sprays. When she walks up to a door it glows, the building gives a little bounce, and its shopkeeper (if it has one) pops into the doorway and waves.
- A floating on-screen joystick in the bottom-left moves the cat, with a walk animation.
- Buildings block movement. Walking into a door enters that building's interior screen. A back arrow returns her to the street.
- Her pet follows her around town.
- Districts open over time: Night City (Update 1), Candy Lane (Update 2), Space Port (Update 3), Spooky Hill (Update 4).
- Each district is closed off by a gate showing a star count. A gate opens once she has enough total stars and has beaten the previous district's boss.
- Total stars = her best stars summed over every song and difficulty (normal plays and boss fights, not Remix).
- Candy Lane gate: 35 stars plus a Night City boss win. Until Update 2 ships, an open gate shows a "coming soon" sign.
- The title screen stays; Play leads into the town. The old song list and shop menus are replaced by the buildings. On the results screen a town button replaces the shop button.
- Interiors are simple rooms with a cute animal shopkeeper and shelves. The existing shop UI is reused inside: preview, then buy or equip.

### Night City buildings (Update 1)
- **Concert Hall:** pick a song, then a difficulty, then play. The boss fight is here too.
- **Town Hall:** walking in starts the missions. It shows 3 daily missions with progress bars, and she taps to collect rewards.
- **Town square fountain:** a daily treasure chest, once per local day. It holds 20–60 fish, or a 10% chance of a random cheap item she doesn't own. Cheap = costs 150 fish or less, and is not a stage, a pet or a Christmas item. If she owns all of them, she gets fish instead. She opens it by walking into it or tapping it.
- **Boutique:** outfits, shoes and decorations.
- **Hat Shop:** hats and glasses.
- **Paint Salon:** fur, patterns, eyes, headbands.
- **Gear Shop:** gear.
- **Sparkle Shop:** tap effects.
- **Stage Designer** (counter inside the Concert Hall): stages.
- **Pet Shop** (new): pets follow her in town and sit beside her cat during songs, cheering on hits. Pets: bunny 300, puppy 350, owl 450, slime buddy (a friendly demon) 500, baby dragon 700, unicorn 900. No tigers. One pet at a time, with a "no pet" option.
- **Radio Station:** daily remix (see below).
- **Her House:** sticker book, trophy shelf (badges), an outfit mirror where she can equip anything she owns, and a favorites wall (pictures only): a podium of her 3 most-played songs with play counts, her cat level, total stars, and the building she visits most.

### Stats hub (grown-ups)
Opened from the grown-up settings (behind the gear hold). Everything stays on the tablet. Counting starts the first time a save loads v3.4.0, so it has no history from before.
- Overview: active minutes today and last 7 days, sessions, songs started, cat level, total stars.
- "Worth a look": short suggestions from the numbers (timing off by 15 ms or more; a song quit on 40% of 4+ plays; a song with under 60% of notes hit over 100+ notes; a lane missed 12 points more than the best lane; never picks Hunter after 10+ plays; 5+ dizzy cats).
- Minutes per day (last 14 days, bar chart, tap a bar for its value).
- Average level, three ways: difficulty picks over the last 30 days (share bar and average, 1 = Kitten to 3 = Hunter), cat level at the end of each day played (last 30 days), and average stars per finished song (30 and 7 days).
- Songs: plays, finished, quit, remix plays, average stars, notes hit, best stars per difficulty.
- Timing and lanes: early/late, Fix timing, hits and misses per lane, songs replayed right away, dizzy cats.
- Town: visits and active minutes per building (song time counts for the Concert Hall and Radio Station).
- Shopping and rewards: fish earned and spent, items bought, most worn in songs, owned but not worn since counting began. Boss fights tried and won, missions claimed, chests opened.
- Active time counts while the screen is on and she touched it in the last minute, or a song is playing. A session starts when she comes back after 10 minutes away.
- Reset all progress does not clear the stats.
- Shopkeepers: Boutique bunny, Hat Shop raccoon, Paint Salon frog, Gear Shop bear, Sparkle Shop mouse, Pet Shop panda, Stage Designer penguin, Town Hall owl.

### Boss fights (Update 1)
- Night City's boss is Final Boss Night, on Hunter only (no difficulty choice). In the Concert Hall it is the boss tile; tapping it starts the fight. A big boss demon sits above the lanes with a health bar.
- Boss health = 27.5% of the score (55% before v3.3.0) of a perfect run on Hunter (every note Perfect and every hold finished, with combo multipliers).
- The fight's stars and best score are saved like a normal song and count toward gates and badges.
- Every hit drains health in proportion to the points earned. On a miss, the boss laughs.
- She wins if the boss's health reaches 0 by the end of the song. Losing still pays out fish (the normal formula), with a "try again" message.
- First win: a badge, an exclusive item (Shadow Wings outfit), and the Candy Lane gate requirement is met.

### Cat levels (Update 1)
- XP per song = round(score / 100) + 25·stars.
- Level n needs 100 + 40·(n−1) XP. Levels go up to 50.
- Each level-up gives 20 fish.
- Some shop items need a minimum level, shown as a lock with the level number (see Shop items).
- XP is earned from every finished play: normal songs, boss fights and Remix.

### Sticker book (Update 1)
- Demon types: one per lane color (4), golden, and boss. Later districts add their own demons.
- Each type has bronze, silver, and gold stickers at 10, 50, and 200 pops.
- Golden demons: about 2% of notes are drawn golden, with the same timing, chosen at random each play. Hitting one gives +10 fish and counts toward the golden sticker.
- A pop is any Perfect, Great or Good. A golden demon counts only toward the golden sticker. During a boss fight every hit counts toward the boss sticker and also toward its lane's sticker.
- Pops count even if she quits a song partway.

### Badges (Update 1)
First Song, Full Combo (no miss or stray), All Perfect, 3 stars on every Night City song, Boss Beaten, Boss with No Miss, 10 / 50 / 100 golden demons, Level 10 / 25 / 50, Shopaholic (10 items), Sticker Collector (all Night City stickers at bronze).
- Badges give no fish.
- All Perfect: every note Perfect and no stray taps. 3 stars on every Night City song: 3 stars on each of the five original song-maker songs at any difficulty (Remix doesn't count); imported songs are a bonus and not needed. Boss with No Miss: win with no misses and no early hold releases; stray taps are allowed. Shopaholic: 10 items bought with fish (free items and gifts don't count).
- Saves from before Update 1 get the badges their progress already earns (for example First Song).

### Daily missions (Town Hall, Update 1)
- 3 missions are picked per local day from this pool:
  - Get 20 Perfects.
  - Play Moonlight Mission.
  - Reach a 30 combo.
  - Pop 3 golden demons.
  - Play on Cat or Hunter.
  - Finish a hold 10 times.
  - Earn 2 stars on any song.
- Rewards are 30–80 fish each, in steps of 10.
- Missions start the first time she walks into the Town Hall. Normal songs, boss fights and Remix all count. Perfects, finished holds and golden demons count even if she quits a song; the others need a finished song.
- Missions reset at local midnight. There are no streaks and no penalty for skipping days.

### Remix (Radio Station, Update 1)
- Every day each song gets a new note pattern, using the same audio, generated from a seed of date + song id.
- Variations: lanes swapped or mirrored, drum fills shifted, and a different selection of notes within the difficulty's spacing rules.
- Remix plays earn 1.2× fish (all fish from that play, golden demons included). Level-up fish are not multiplied.
- All songs are in the Radio Station, with Final Boss Night as a normal song (no boss). She picks a difficulty as usual.
- Remix stars and best scores are kept separately (`remixBest`). They don't count toward gates or the 3-star badge, but Remix plays give XP and count for missions, stickers and badges. The first-clear bonus applies once per Remix song and difficulty.
- How a remix is built: notes come from all three of the song's charts; a seeded random weight picks among them using the difficulty's minimum gap and hold rules (Kitten 1 s, Cat 0.55 s, Hunter 0.3 s); about 15% of drum notes are dropped; the lanes are swapped or mirrored with one of 6 patterns. No chords.

### Later updates
- **Update 2:** Candy Lane. 3 new songs plus a boss song (via `tools/song-maker`), new store stock, and the Dance Studio, where her cat dances to any song in her current look.
- **Update 3:** Space Port and the Recording Studio song maker. She taps notes on an 8-step × 4-lane grid, the game plays it back with a synth, and it becomes a playable level.
- **Update 4:** Spooky Hill and house decorating, with a furniture store and free placement inside her house.

### Not doing
- 2-player mode.
- Play-time limit.
