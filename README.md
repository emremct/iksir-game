# İksir

A small 3D story game for phones, made from a video three friends filmed with a phone in one school break. It plays in 2006.
Ömer, Onur and Emre decide to make a potion of invisibility at Gaziosmanpaşa Anadolu Lisesi. It works on Onur. Almost.

**Play:** https://emremct.github.io/iksir-game/ (turn the phone sideways; it also runs on a computer)

| | |
|---|---|
| ![Story](screens/story.jpg) | ![The canteen](screens/corridor.jpg) |
| ![Dance](screens/dance.jpg) | ![Invisible Onur](screens/shoes.jpg) |
| ![Arguing](screens/argue.jpg) | ![The Galata tower](screens/taksim.jpg) |
| ![Güzin Hoca](screens/guzin.jpg) | ![The bench on the avenue](screens/bench.jpg) |

## The chapters

1. **Andımız**: 2006, last year of school, all three are eighteen. The morning oath in the yard
2. **Arka Köşe**: their corner in the back row. Fill in a cartoon magazine, draw the headmaster, find three bands on the radio
3. **Dans**: a rhythm game to Emre's tape, until Güzin Hoca comes in
4. **Fikir**: a boring break and an idea
5. **Malzemeler**: walk through the school and find chalk, eraser crumbs, a cup and two colas
6. **25 Kuruş**: Onur collects 1.50 YTL for a hot dog, a quarter at a time, and drowns it in mayonnaise
7. **Formül**: remember the order of the signs on the blackboard
8. **Karışım**: pour, shake, drop, stir
9. **Kura**: who has to drink it?
10. **İksir**: Onur drinks
11. **Görünmez**: you are a pair of shoes; stand still when somebody looks
12. **Uçan Sosisli**: lunch flies by
13. **Taksim**: the evening walk from Karaköy up to Taksim, with one cigarette for three at the foot of the Galata tower. Then a bench on the avenue: they give the women who walk by marks out of ten, until one of them gives the marks back

In between, Onur argues with every teacher he meets. Quick and cheeky answers make him cooler.

The game is in Turkish, with voices and subtitles. The narrator's scenes look like the phone camera of 2006, and the pictures taken on the way end up in an album.

## Controls

Left thumb walks, right thumb looks around, the green button uses things. On a computer: WASD or arrow keys, mouse drag, E.
Add `?bolum=6` to the address to start at chapter 6, `?hemen` to skip the opening, or `?fps` to see the speed.

## Working on it

Godot 4.8, Compatibility renderer. Open `project.godot`.

- `scripts/story.gd` is the script of the film, chapter by chapter; each mini-game has a file of its own.
- `web/intro` is the opening in the browser, an old computer that dials in (three.js and GSAP).
- `art/real.py` builds the realistic people in Blender with MPFB (MakeHuman) and `art/crowd_real.py` the rows in the yard; `art/tree.py` and `art/backdrop.py` make the trees and the houses. `art/people.py` made the drawn people of the first versions. `art/motion.py` turns recorded movements into `assets/motion/clips.json`.
- `art/lines.py` has every line that is spoken.
- `art/` holds the Python and Blender scripts that make the school, the people, the baked light, the sounds and the voices.
- `tools/export.sh` builds the browser version into `build/web`; the published copy is the `gh-pages` branch.
- Tests (GUT): `tools/test.sh` runs all test files side by side. Not with `--headless`: the empty renderer reports an error of its own in the full playthrough.
- Textures must not be VRAM-compressed: Safari's graphics process crashes on, or garbles, compressed uploads.

## Credits

The school, the street, people, props, posters, cartoons, music and sound effects were made for this game. The bands and the magazine are invented.

| What | From | Licence |
|---|---|---|
| Terrain3D 1.1 (hills) | Tokisan Games | MIT |
| Sky3D 2.1 (sky) | Tokisan Games, J. Cuéllar | MIT, see `addons/sky_3d/ThirdParty.md` for its pictures |
| Phantom Camera 0.12 (cameras) | Marcus Skov | MIT |
| GUT 9.7 (tests) | Butch Wesley | MIT |
| `beige_wall_001`, `plastered_wall`, `terrazzo_tiles`, `oak_wood_planks`, `plywood`, `clean_asphalt`, `cobblestone_floor_04`, `concrete_pavers`, `fabric_pattern_07` | [Poly Haven](https://polyhaven.com) | CC0 |
| `Ground037`, `Rock023` | [ambientCG](https://ambientcg.com) | CC0 |
| Bodies, skins, hair and clothes of the people: [MakeHuman](http://www.makehumancommunity.org) base mesh and community asset packs, put together with the Blender add-on MPFB | MakeHuman community | CC0 |
| `urban_courtyard_02` (houses), `tree_small_02` (trees), `medieval_blocks_05`, `cobblestone_square`, `pavement_03`, `asphalt_02`, `leafy_grass`, `painted_plaster_wall`, `terrazzo_tiles`, `oak_veneer_01`, `wood_table_worn`, `decor_shop`, `witsand_woolshop`, `warm_restaurant_night` (shop windows) | [Poly Haven](https://polyhaven.com) | CC0 |
| Synthetic voices of the cast: Eleven v4 | [elevenlabs.io](https://elevenlabs.io) | free plan: non-commercial, with credit |
| Universal Animation Library (walks, gestures, dances) | [Quaternius](https://quaternius.com) | CC0 |
| three.js (opening) | three.js authors | MIT |
| GSAP (opening) | Webflow | [standard licence](https://gsap.com/standard-license), free of charge |
| Synthetic voices of the crowd: Piper, model `tr_TR-dfki-medium` | [Piper voices](https://huggingface.co/rhasspy/piper-voices) | CC BY-NC-SA 4.0 |

Because of the voices, the recordings in `assets/voice` may be shared and changed only for non-commercial use, with credit and under the same licence.
The voices are computer voices, not the real people. The faces are invented too: hair, glasses and clothes follow the film, but nobody is a copy of a real person.
