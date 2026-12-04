# TaCZ Gun-Skin Pipeline

> Porting a server's gun skins into **TaCZ** resource packs — and the tooling that makes 40+ skins repeatable instead of hand-edited.

A Minecraft gun-mod asset project: take skin packs from a Battlefield-656 community server, re-anchor their models and display configs for TaCZ 1.1.8, tune audio and recoil, verify every reference, and ship an installable pack.

```
40+ skins · 5 resource packs merged · every cross-reference verified before release
```

## Why this is not "drag the zip into the folder"

A gun skin in TaCZ is not an image. One skin is a **contract** between seven files:

```
geo.json        geometry + the anchors the aiming camera sits on
texture.png     the 128×128 UV atlas
animation.json  reload / draw / inspect timelines
state machine   which animation plays when
display json    muzzle flash offset, shell ejection, ADS zoom, sight picture
sound events    fire / reload / bolt
index + lang    the id the game resolves, and its display name
```

Any single mismatch (a stale anchor, a missing UV island, a sound event pointing at a deleted file) surfaces as "the model is fine but aiming throws the gun off-screen" or "silent gun" — hours of guessing. So the pipeline verifies references **mechanically**, not visually.

## Pipeline

```
  source pack ──► scan_target ──► scan_pack ──► build_tacz_skin ──► verify_pack ──► pack
  (any layout)    what's in it    what's missing   re-anchor + remap    every ref ok?
                                                   audio_gain
                                                   damp_recoil
```

| Script | Job |
|---|---|
| `scan_pack.py` | Inventory one pack: models, textures, animations, display entries, sound refs. Emits a machine-readable manifest. |
| `scan_target.py` | Diff a source pack against the TaCZ schema: what the target needs that the source does not have. |
| `build_tacz_skin.py` | Assemble a TaCZ-ready skin: copy assets, rewrite ids, recompute anchors, emit `index`/`display`/`lang` entries. |
| `verify_pack.py` | Walk every reference in the finished pack and fail loudly on a dangling id, missing texture, or unused asset. |
| `audio_gain.py` | Normalize loudness across a pack so one gun is not twice as loud as the next. |
| `damp_recoil.py` | Scale recoil values per skin so a ported gun does not kick like its source game. |

## The anchor rule (the part that bites everyone)

TaCZ puts the **aiming camera on `iron_view`**. In many source packs, `iron_view`, `idle_view` and `camera` all carry the *model viewer's* camera values — which sit behind and above the model. Copy those verbatim and the whole gun flies off-screen the moment you aim.

The rule that held across 235 installed guns:

```text
iron_view.x = muzzle.x
iron_view.y = muzzle.y + 2.05 … 2.47
iron_view.z = muzzle.z + 0.809 × model_z_length      (camera sits ≈9.2 behind the model rear)
idle_view   = iron_view + [3.4, 1.4, 3.2]             (one measured reference: [3.4375, 1.485, 3.375])
camera      = idle_view

check: camera → model rear margin ≈ 9
```

## What ships

| Path | Content |
|---|---|
| `packs/BF656_…_v79_40套.zip` | Main integration pack — 40 skins (RSWS / Blue Archive series) |
| `packs/BF656_…_bf1rar_v1.zip` | Single-gun skin (Thompson Annihilator) |
| `tables/枪皮总表_v7_带图.html` | Full skin table with previews |
| `tables/服务器枪械清单.html` | Server gun inventory |
| `docs/` | Directory map, merge notes for the 77-skin integration, session history |
| `skill/tacz-gun-skin/` | The reusable procedure: SKILL.md + pitfalls + reference paths + the scripts above |

## Install (player side)

1. Drop the zip into `.minecraft/versions/<version>/resourcepacks/`
2. Append `file/<pack>.zip` to `resourcePacks:` in `options.txt` — **later entries win**
3. Skin packs must come **after** the main integration pack; one skin per gun
4. Fully quit the game before copying (files are locked while running)

## Repo layout

```
packs/     release-ready zips
tables/    generated HTML tables
docs/      process notes, merge history, directory conventions
skill/     the reusable skill: procedure + scripts + pitfalls
```

## License / attribution

Skins are ports of community-made assets and are shared for use on the originating server. Original art belongs to its authors.
