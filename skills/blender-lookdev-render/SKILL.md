---
name: blender-lookdev-render
description: Lighting, camera composition and rendering in Blender for presenting assets - character and monster turntables, Roblox game icons and thumbnails, horror mood stills and promo shots - with focal-length and angle choices (eye-level vs low-angle threat shots), rule of thirds and negative space, three-point, rim-heavy horror, practical-motivated and HDRI light-path-split setups, AgX and exposure, Cycles vs EEVEE, denoising and sample budgets, and a render-and-critique loop. Includes a tested turntable script (studio, horror and clean moods, contact sheet, MP4). Use when the user wants a render, turntable, thumbnail, icon, promo image or showcase of a model or creature, asks for better lighting or camera framing of an asset, or says a render looks flat, washed out, dark, noisy or amateur.
---

# Look-dev and presentation renders

A good asset can look amateur under bad light and a bad lens. This skill covers single assets and characters.
Use `blender-diorama` for whole scenes and environments, `blender-film` / `blender-car-film` for animated
cinematic shots, and the global **lighting standard** in CLAUDE.md for in-game (Roblox) lighting.

## When to use
- Review renders during modeling, texturing and rigging (every hand-off should come with a turntable).
- Final presentation: turntables, game icons, Roblox thumbnails, store and social images, monster reveals.

## Workflow

### 1. Decide what the image must say
One sentence: "the ghoul is huge and close", "this pet is cute and readable at 150 px". That decides lens,
angle and light. A review turntable says "show everything honestly". A promo still says one emotion.

### 2. Camera and composition
| Goal | Lens (full-frame equiv.) | Angle |
|---|---|---|
| Honest review / turntable | 70–100 mm | 0–15° above centre, so the perspective barely distorts |
| Character portrait / icon | 85–135 mm | eye level, face on a third |
| **Threat / horror monster** | 24–35 mm close, or 50 mm | **low angle** (camera below the chest, looking up) makes it tower over the viewer. Big foreground hands and claws |
| Vulnerability (prey, player) | 35–50 mm | high angle looking down |
| Roblox thumbnail (16:9) | 35–50 mm | 3/4 view, subject on the left or right third with action/space in the other two |

- **Rule of thirds** for promo stills. **Centre** for icons and turntables.
- **Negative space** sells horror: dark, empty frame area that the creature is facing or emerging from.
  Leave 30–50% of the frame for it.
- Silhouette must read against the background. Put a lighter or darker plane behind the edge you care about.
- Depth of field only for promo stills (f/2.8–5.6, focus on the eyes). Never on review renders.

### 3. Light setups
Rules from the user's standard apply: every light has a reason, no flat equal lighting, no blown whites.

- **Studio three-point (review)**: warm key 45° front-left above; cool fill from the opposite side at 25–35%
  of the key's power; rim behind at 100–150% of the key to separate the silhouette. Soft (large) areas.
- **Horror rim-heavy**: weak or no front key. A strong, small, cold rim behind and above; low under-light
  (from below the face) at a low power; a dim warm "practical" bounce for colour contrast; near-black world.
  Contrast ratio key:fill around 8:1. Show *less*: let the silhouette and eyes do the work.
- **Practical-motivated**: lights where the scene has sources (torch, window, emergency light). Shape and colour
  follow the source, and the creature catches the edge of it.
- **HDRI with a light-path split**: an HDRI lights the scene, while the camera sees a plain backdrop or gradient
  (Light Path → Is Camera Ray mix in the world). `blender-diorama`'s `world_backdrop()` does this.
- Power scales with distance squared. The turntable script scales its lights by the subject radius² so any size works.

### 4. Colour management, engine, samples
- View Transform **AgX** (default in 4.x/5.x). Looks: Base Contrast for review, Medium High Contrast for mood.
  Adjust **exposure**, not light power, for overall brightness at the end.
- AgX desaturates bright colours toward white, so saturated emissive (eyes, embers) needs a very saturated input
  at a modest strength (blender-diorama lesson).
- **Cycles** for final and for anything with subsurface, glass, volumes or accurate shadows. **EEVEE** for fast
  previews, animation previews and stylised assets.
- On the user's RTX 4060 (OptiX): 64–128 samples + OptiX denoise for stills, 32 for review turntables, adaptive
  sampling threshold 0.01–0.02. 1080p stills take seconds to a minute. Turn denoising off for maps you'll bake.

### 5. Turntable script (tested)
```
blender -b asset.blend --python scripts/turntable.py -- --out C:/abs/tt --object Creature \
   [--frames 8] [--size 768] [--engine cycles|eevee] [--samples 64] [--elev 12] [--lens 70] \
   [--mood studio|horror|clean] [--transparent] [--contact] [--mp4]
```
- It frames the object from its world bounding box, adds lights, camera and world in a temporary collection,
  and never saves the .blend. Output: `tt_###.png`, plus `contact.png` (numpy grid) and `turntable.mp4` (if ffmpeg is on PATH).
- `--mood clean --transparent` = icon or thumbnail source with alpha. `--mood horror --lens 35 --elev -8` =
  a low-angle threat look.
- Verified 2026-11-08 in Blender 5.2.2: studio mode (Cycles, 8 frames, contact sheet and MP4) and horror
  mode (EEVEE, 4 frames) both rendered correctly.

### 6. Render → critique → fix
After each render, Read the PNG and write the 3 biggest problems in this order:
1. Read and silhouette: is the subject instantly clear? Is the threat or appeal there?
2. Light: does the direction make sense, are there shadows under the forms, does the rim separate the subject, any blown whites or crushed blacks?
3. Material response: are roughness differences visible? Is skin plastic? Is metal grey?
4. Composition: crop, thirds, negative space, tangents (edges touching the frame or other shapes).

Fix the biggest one, re-render, repeat. Usually 3–4 passes.

## Best practices
- Keep a reusable `lookdev.blend` per project with the camera and lights saved. Append the asset.
- Use a neutral mid-grey floor or backdrop for reviews (albedo about 0.18), never pure white.
- Roblox icons: render at 1024² with alpha, a 10% safe margin, and keep the silhouette readable when scaled to 150 px.
- Thumbnails: 1920×1080, make one clear focal point, and test at 25% size.

## Common mistakes
- A wide lens close to a face for a "review" render (distorted proportions you then "fix" in the mesh).
- The light from the camera position: flat, no form.
- Raising light power until it's bright → blown highlights. Adjust exposure instead.
- Horror shots lit like a product shot (everything visible = nothing scary).
- Judging materials under a single coloured light.
- Denoiser smearing fine detail at very low samples. Judge textures at 128+ samples.

## Quality standard (checklist)
- [ ] Purpose sentence written; lens and angle chosen from it
- [ ] Light direction motivated; key, fill and rim ratios intentional; no blown whites or detail-less blacks
- [ ] Silhouette separates from the background
- [ ] Turntable shows all sides at 70–100 mm with no distortion
- [ ] Icons and thumbnails tested at small size
- [ ] At least one critique pass done with written findings

## Roblox compatibility
- Blender renders are for review and marketing. In-game look comes from Roblox lighting (Future, ShadowMap),
  SurfaceAppearance and the place's Lighting settings. Always also capture the asset **in Studio** under the
  game's real lighting before calling it done (screen_capture via the Studio MCP).
- Icon and thumbnail uploads go through Studio or the Creator Dashboard under the user's account. Prepare the files and ask.

## Trusted docs
- Cameras: https://docs.blender.org/manual/en/latest/render/cameras.html
- Lights: https://docs.blender.org/manual/en/latest/render/lights/light_object.html
- Color management (AgX): https://docs.blender.org/manual/en/latest/render/color_management/index.html
- Cycles sampling: https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html
- EEVEE: https://docs.blender.org/manual/en/latest/render/eevee/index.html
- Roblox lighting: https://create.roblox.com/docs/environment/lighting
