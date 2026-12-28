# Dark comic style guide

The whole game looks like one page of a grim, hand-inked comic: Mignola-style solid blacks, flat dirty
colours, hatching, and a few poisonous glowing accents. All art is drawn in code with one kit
(`art/src/ink.py`), so anything built with it matches.

## Rules

1. **Black does the work.** Every form has a thick black outline and a solid black shadow on its lower
   right. The kit does this for you: call `shape / ell / blob / poly / rect / limb / tube` and never draw
   raw gradients, soft blurs or thin grey outlines.
2. **Flat, dirty colour.** Use the `PAL` materials. Big areas are muted (iron, rust, bone, wood, cloth,
   sick, grey). Saturated colour is only for the signature glow, blood, banners and warning stripes, and
   covers at most ~15% of a sprite.
3. **One signature glow per tower or monster** (`glow`, `glow_line`, `eye`): it must be visible at game size.
4. **Silhouette first.** Sprites are 35 to 150 game pixels tall on a phone. Exaggerate: big heads, hands,
   weapons, horns, jaws. If the shape is not readable as a black cut-out, redesign it. Skip details under
   1.5 px at game size.
5. **Grim, not gory, not cute.** Skulls, gas masks, chains, stitches, spikes, rust, cracked bone, hoods,
   glowing slit eyes, bared teeth. No smiles, no round friendly eyes. Teen rating: no open guts, no gore.
6. **Light from the upper left**, always.
7. **Coloured rim light** (`rim="#a6e01e"` and friends) on the shadow side of the main masses of monsters,
   so they separate from the road.
8. Large `sh` values swallow a shape: check that every big form still shows its flat colour on 50%+ of it.

## Kit cheat sheet (`from ink import ...`)

`shape(d, mat, sw, sh, hl, hatch, rim)` is the base of everything: `sw` outline, `sh` black shadow width,
`hl` light edge width. `ell(cx,cy,rx,ry,mat)`, `circ(cx,cy,r,mat)`, `blob(points,mat,tension=1)` (smooth closed
curve; tension 0 = straight sides), `poly(points,mat)`, `rect(x,y,w,h,mat,r=0)`, `limb(p1,p2,w1,w2,mat)`
(tapered capsule), `tube(path_d,w,mat)` (pipes, tails, cables), `brush(points,w,color)` (tapered ink stroke: cracks,
folds, brows), `line(path_d,w,color)`, `flat(path_d,color)`, `poly_s(points,color)` (plain fill),
`spots(cx,cy,r,n,size)`, `rivets(points)`, `glow(cx,cy,r,color)`, `glow_line(path_d,color,w)`, `eye(cx,cy,r,color,angry)`,
`skull(cx,cy,s)`, `trefoil(cx,cy,r,color,bg)`, `hazard(x,y,w,h,n)`, `group(svg,dx,dy,scale,rot,about)`, `ell_d / smooth_d / poly_d`
return path strings. `mat` is a `PAL` name, a `"#rrggbb"` or a `(light, flat, deep)` tuple. Read `ink.py` for details.

## Towers

`art/src/towers/<id>.py`, built by `art/src/build_towers.py`; `towers/bolt.py` is the reference.

- Units are game pixels. The pad centre is (0, 0); the pad is a 64 x 50 ellipse. Up is negative y.
- Seen in three-quarter view from above: bases are drums, slabs or crates with a visible top ellipse and front.
- Size: L1 about 50 wide x 45 tall, L2 58 x 55, L3 66 x 65, L4 72 x 78, L5 80 x 95 (crown, floating parts).
  Base footprint never wider than 72. Everything inside x -88..88, y -128..48.
- Seven states that are clearly the same tower growing up: 1 scrap and wood, 2 iron and rust plates, 3 dark
  steel with gold or bone trim, 4a / 4b two visibly different specialisations, 5a / 5b their monstrous final forms with a
  crown, orbiting or floating parts and an aura ring.
- Split into layers for animation (`layer(name, svg, z, pivot, parent, **anim)`, options documented in
  `build_towers.py`). Every tower needs a static base plus at least two moving layers from level 1, more at
  higher levels. Guns get `aim=True`: draw them pointing RIGHT; the game rotates them around `pivot` and mirrors
  them vertically when they face left. Children of an aiming layer use `parent="turret"`.
- `muzzles`: points (same coordinates, rest pose) where shots appear. For non-aiming towers put the glowing tip.
- Loaded ammunition uses `reload=(dx, dy)`: it vanishes when fired and slides back in.

## Monsters

`art/src/monsters/<id>.py`, built by `art/src/build_monsters.py`; `monsters/goblin.py` is the reference.

- Side view facing RIGHT, feet on y = 0, pivot at the joint. `height` is the drawn height in your units and
  `r * fit` the height on screen in game pixels (`r` is fixed by the game).
- Legs are two parts: thigh (`swing`) and shin with foot (`knee`, child of the thigh); near and far legs in opposite
  phase. Bodies and heads sway a little (`swing=0.05, freq=2`). Tails, cloaks, jaws, chains and tentacles
  use `drift`. Give every monster at least one secondary motion besides its legs.
- z order: far limbs 0 to 1, near limbs above the torso. Far limbs are darker (use a darker material).
- `cast` on a weapon arm or jaw: angle while the monster uses its ability.
- `style`: biped, quad, flyer, float, worm or cart. Worms are built from parts named `seg`, `tail` and a head, with
  `extra=dict(segments, spacing, wave, taper)`.

## Battlefields

`art/src/maps.py` bakes each level into `game/art/maps/level_XX.webp` from the level JSON; `props_wN.py` holds the
scenery of world N (`PROPS` small things, `LANDMARKS` one big set piece per map).

- Scenery is darker and duller than the road and the units. Bright accents only in small spots.
- Props stand on y = 0 with their base centred on x = 0, seen slightly from above.
