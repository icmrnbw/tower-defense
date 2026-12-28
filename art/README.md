# Art

Every picture in the game is drawn by code in one style, the grim inked comic described in
[docs/comic-style.md](../docs/comic-style.md). `src/ink.py` is the drawing kit: it turns simple shapes into SVG with black
outlines, solid shadows and hatching, renders them with headless Chromium and roughens the result (wobbling lines, paper grain).

| Generator | Draws | Into `game/art/` |
|---|---|---|
| `build_towers.py [id ...]` with `towers/<id>.py` | 11 towers x 7 states, split into moving layers, plus menu icons | `towers/<id>/` |
| `build_monsters.py [id ...]` with `monsters/<id>.py` | 23 rigged monsters and bosses, plus boss portraits | `monsters/`, `portraits/` |
| `maps.py [level ...]` with `props_w1.py` to `props_w5.py` | the battlefield of each level from its JSON, plus menu thumbnails | `maps/` |
| `fx_sheets.py [name ...]` | explosions, mushroom cloud, splashes, puddles, decals (hand-timed frame sheets) | `fx/` |
| `ui_art.py [group ...]` | icons, panels, KA-BOOM lettering, logo, launcher icon, projectiles | `ui/`, `words/`, `shots/` |

Build (needs Python with Pillow and numpy, Node with Playwright):

```
cd art/src && export PLAYWRIGHT_MODULE=$NODE_PATH/playwright
python3 build_towers.py bolt
python3 maps.py 1 2 3
```

After `game/tools/gen_levels.py` changes a road or a pad, bake that level's map again. Then run `godot --headless --import` in `game/`.

The lettering font is Bangers (SIL Open Font License, `game/art/fonts/`).
