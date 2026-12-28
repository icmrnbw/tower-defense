# Bastion Lanes (working title)

A 2D arcade tower defense game for Android / Google Play, built with **Godot 4.4** (GDScript).

- Design: [docs/GDD.md](docs/GDD.md)
- Art style: [docs/comic-style.md](docs/comic-style.md)
- Art generators: [art/README.md](art/README.md)
- Game project: [`game/`](game/) (open `game/project.godot` in Godot 4.4+)

![Nuke](docs/screenshots/nuke.jpg)

## Current state: full content in the dark comic style

- **Look:** one grim, hand-inked comic. Solid blacks, hatching, dirty colours, KA-BOOM lettering, baked battlefields, comic-page menus.
- **Campaign:** 50 levels in 5 worlds (Dead Vale, Bone Dunes, Frozen Graves, Black Foundry, Void Rift), world map with unlocks and saved stars.
- **Layouts:** single lanes, long loops, forks, merging spawns, parallel lanes (2 and 3), crossing lanes, four-gate crossings, and air routes.
- **World mechanics:** sandstorms shrink tower range (World 2), ice patches speed enemies up (World 3), power-node pads give +25% damage (World 4), rifts teleport enemies between lanes (World 5). Worlds 2 and 3 also bring fire and frost resistant enemies.
- **11 towers**, each with 5 levels and a branch choice at level 4, 7 looks per tower: Bolt, Cannon, Acid Vat, Frost Spire, Nuke Silo, Tesla Coil, Railgun, Inferno, Skyhunter, Amplifier, Prism Laser. Towers unlock as the campaign goes on (see `unlock` in `towers.json`).
- **Nuclear weapons:** the Nuke Silo tower (MIRV or Tsar Bomb at level 4) and the player's own Nuke, charged by kills and dropped anywhere on the map. Both leave radiation.
- **Puddles:** acid, lava and radiation stay on the road and hurt whatever walks through them.
- **13 enemies and 10 bosses**, all rigged and animated: walk cycles, flapping, casting, burrowing, and a different death for bolts, blasts, nukes, acid, fire, lightning and frost. A boss stands on every level ending in 5 or 0, each testing a different tactic.
- **Balance:** a heuristic bot plays every level headless and `tools/balance.py` tunes each level's enemy HP until the bot wins while losing some lives.

Not built yet (from the GDD): tower loadout limit, research tree, conveyor belts, Veteran and Endless modes.

## Where things live

| Path | What |
|---|---|
| `game/data/towers.json` | All tower stats per level/branch. Balance here, no code changes needed |
| `game/data/enemies.json` | Enemy stats |
| `game/data/levels/*.json` | Generated levels: paths, air paths, pads, modifiers and waves |
| `game/tools/gen_levels.py` | Level generator (layouts, pads, waves, difficulty curve). Bake the maps again after it changes a road |
| `game/tools/balance.py` | Bot playtests every level and tunes difficulty (`tools/tuning.json`) |
| `game/scripts/game.gd` | Level runner: waves, economy, building, input, nuke, puddles |
| `game/scripts/tower.gd`, `enemy.gd`, `projectile.gd`, `nuke.gd`, `fx.gd` | Gameplay objects |
| `game/scripts/tower_rig.gd`, `monster_rig.gd`, `monster_corpse.gd` | Animated rigs of towers and monsters, death animations |
| `game/scripts/comic.gd` | Shared comic look: palette, sprites, panels, lettering |
| `game/scripts/hud.gd`, `nuke_button.gd`, `menu.gd` | In-level UI and world map |
| `game/scripts/screen_fx.gd`, `ambience.gd` | Vignette, nuke flash, weather of each world |
| `game/scripts/bot.gd` | Headless test player |
| `game/scripts/showcase.gd` | Staged battles for screenshots and art checks |
| `art/src/` | Generators of all art |

## Running

Open `game/project.godot` in Godot 4.4 and press Play.

Headless playtest of one level (prints a JSON result):

```
cd game && godot --headless --fixed-fps 60 res://scenes/main.tscn -- --level=level_07 --autotest=auto
```

Regenerate levels and rebalance everything:

```
cd game && python3 tools/gen_levels.py && GODOT=/path/to/godot python3 tools/balance.py 8
```

Staged battle with screenshots (needs a display, e.g. `xvfb-run`); all options are listed at the top of `scripts/showcase.gd`:

```
cd game && godot --rendering-driver opengl3 --fixed-fps 30 res://scenes/main.tscn -- --level=level_05 --showcase --towers=silo:4b@3,venom:5b@5 --enemies=brute*8 --nuke_at=4 --shot_times=4,5,6 --quit_at=8 --shots=/tmp/shots
```

![Upgrades](docs/screenshots/upgrade.jpg)
![Acid](docs/screenshots/acid.jpg)
![World map](docs/screenshots/menu.jpg)

## Download

The latest test build is [apk/bastion-lanes-debug.apk](apk/bastion-lanes-debug.apk), signed with a throwaway key. Uninstall any earlier build first (each build machine signs with a different debug key).

## Building the Android APK

`game/export_presets.cfg` has an "Android" preset (arm64 + armv7, landscape, includes `*.json`). With Godot 4.4.1 export templates installed and the Android SDK/keystore set in Editor Settings:

```
cd game && godot --headless --export-debug "Android" ../build/bastion-lanes-debug.apk
```

The committed build uses `--export-release` signed with a test key: it runs faster and stays under GitHub's 100 MB file limit. Textures are stored lossy for the same reason (`importer_defaults` in `project.godot`; maps get their own setting from `art/src/maps.py`).
