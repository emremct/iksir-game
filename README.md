# İksir

A small 3D story game for phones, made from a video three friends filmed in one school break in 2008.
Ömer, Onur and Emre decide to make a potion of invisibility. It works on Onur. Almost.

**Play:** https://emremct.github.io/iksir-game/ (turn the phone sideways; it also runs on a computer)

| | |
|---|---|
| ![Story](screens/story.jpg) | ![Corridor](screens/corridor.jpg) |
| ![Yard](screens/yard.jpg) | ![Invisible Onur](screens/shoes.jpg) |

## The chapters

1. **Fikir**: a boring break and an idea
2. **Malzemeler**: walk through the school and find chalk, eraser crumbs, a cup and two colas
3. **Formül**: remember the order of the signs on the blackboard
4. **Karışım**: pour, shake, drop, stir
5. **Kura**: who has to drink it?
6. **İksir**: Onur drinks
7. **Görünmez**: you are a pair of shoes; stand still when somebody looks
8. **Son**

The game is in Turkish, with voices and subtitles.

## Controls

Left thumb walks, right thumb looks around, the green button uses things. On a computer: WASD or arrow keys, mouse drag, E.
Add `?bolum=4` to the address to start at chapter 4, or `?fps` to see the speed.

## Working on it

Godot 4.8, Compatibility renderer. Open `project.godot`.

- `scripts/story.gd` is the script of the film, chapter by chapter; each mini-game has a file of its own.
- `art/` holds the Python and Blender scripts that make the school, the people, the baked light, the sounds and the voices.
- `tools/export.sh` builds the browser version into `build/web`; the published copy is the `gh-pages` branch.
- Tests (GUT): `godot --path . -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit`. Not with `--headless`: the empty renderer reports an error of its own in the full playthrough.
- Textures must not be VRAM-compressed: Safari's graphics process crashes on, or garbles, compressed uploads.

## Credits

The school, people, props, music and sound effects were made for this game.

| What | From | Licence |
|---|---|---|
| Terrain3D 1.1 (hills) | Tokisan Games | MIT |
| Sky3D 2.1 (sky) | Tokisan Games, J. Cuéllar | MIT, see `addons/sky_3d/ThirdParty.md` for its pictures |
| Phantom Camera 0.12 (cameras) | Marcus Skov | MIT |
| GUT 9.7 (tests) | Butch Wesley | MIT |
| `beige_wall_001`, `plastered_wall`, `terrazzo_tiles`, `oak_wood_planks`, `plywood`, `clean_asphalt`, `concrete_pavers`, `fabric_pattern_07` | [Poly Haven](https://polyhaven.com) | CC0 |
| `Ground037`, `Rock023` | [ambientCG](https://ambientcg.com) | CC0 |
| Synthetic voices: Piper, model `tr_TR-dfki-medium` | [Piper voices](https://huggingface.co/rhasspy/piper-voices) | CC BY-NC-SA 4.0 |

Because of the voices, the recordings in `assets/voice` may be shared and changed only for non-commercial use, with credit and under the same licence.
The voices are computer voices, not the real people.
