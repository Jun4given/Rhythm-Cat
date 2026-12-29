# Town art (Blender)

The Night City town is modelled and rendered in Blender by one script, `town.py`. The models are made
from code (boxes, cylinders, spheres and extruded outlines), so the art is original and easy to change.

## Render

Needs Blender 4.x (`apt-get install blender` works). No GPU or denoiser is needed; Cycles runs on the CPU.

```bash
blender -b -P tools/town-art/town.py                       # everything, final quality (~25 min on 4 cores)
blender -b -P tools/town-art/town.py -- --only hats        # one sprite (names: building ids, tree, lamp, fount, sky, ground)
blender -b -P tools/town-art/town.py -- --preview          # quick, grainy test renders
```

It writes into `town/`:

| File | What it is |
|---|---|
| `b-<id>.webp` | one sprite per building, seen from the front and 30° above, 2 px per world unit |
| `tree.webp`, `lamp.webp`, `fount.webp` | props, same camera |
| `ground.webp` | the whole town floor seen from straight above, 1 px per world unit (2450 × 1460), with lamp, door and fountain light |
| `sky.webp` | night sky, moon and skyline for world y 0–560 |
| `town.json` | each sprite's size, its anchor (where it stands on the map), the icon badge, and the doors, windows, marquee bulbs and antenna light the game animates |

## Rules

- The layout in `town.py` (`BLD`, `TREES`, `LAMPS`, `FOUNT`) must match `index.html`. Move a building in both.
- The game draws the picture icons onto the round badges, the soft shadows under buildings and trees, and all
  the animation. Blender only makes still images.
- After re-rendering, bump `VERSION` in `sw.js`. A new file also goes in its `TOWN` list.
