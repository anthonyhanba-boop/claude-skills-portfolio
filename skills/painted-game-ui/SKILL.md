---
name: painted-game-ui
description: Build front-page-quality Roblox menus (shops, rebirth, daily rewards, settings, reward reveals) the way top games do them - painted bitmap chrome (frame, ledge, card faces, glossy 9-slice buttons, ribbons) plus chunky pixel-voxel sticker icons, all generated locally by our own Python (no paid tools, no stock assets), uploaded privately, then assembled in Luau with research-backed motion. Use whenever the user wants UI that "looks way better", "like top games", "like this video/TikTok", a themed/seasonal shop, a gamepass/dev-product store, a purchase reveal, or says current UI looks flat, plain, generic or AI-made. Pair with roblox-ui (layout/scaling) and roblox-monetization (receipts).
---

# Painted game UI

Learned on Crash Works (throw a ragdoll!, 2026-12-08) from three reference videos the user sent
(a Valentine shop, a Christmas shop, an ice-themed settings/rebirth/daily set). The lesson:
**premium Roblox menus are painted images, not Frames with gradients.** The frame, ledge, card
backdrops and buttons are bitmaps; icons are chunky outlined stickers; decorations hang off the frame.
Plain `Frame + UIGradient + UIStroke` UI always reads as "made in Studio". Copy the quality, never the art.

## What makes the references look expensive (check every screen against this)
1. **Painted window**: bevelled material frame + a themed top ledge (snow, frosting, hazard stripes) that overhangs the sides; a textured inner well (bricks, diamond plate); a title plate the title text sits on.
2. **Stickers break the frame**: an icon over the title corner, a mascot peeking from a side, props at the bottom corners, something hanging and swinging. They overlap the frame edge.
3. **Card faces are glowing scenes**: radial gradient bright centre, soft rays, sparkles, vignette, floor shadow. Gold inner rim + dark outer rim + hard drop shadow.
4. **Art is chunky and outlined**: pixel-voxel or painted-3D, thick dark outline, light top-left, hue-shifted shading, one gloss cluster. Art is big (60-80% of card height) and breaks the card's top/left edge.
5. **Two-tone heavy italic titles** ("2X" white + "CASH" yellow), subtitle with a highlighted word ("Earn **2x** cash"), all with a thick ink stroke.
6. **Glossy green price pills** with a currency glyph; yellow = OWNED, steel = SOON, red = X.
7. **Section headers are ribbons** with decoration running to both edges (garland / hazard tape + lights).
8. **Motion**: window pops, cards cascade, rays spin, mascot bobs, lights pulse, shine sweeps the hero, purchase = rays burst + item pop + confetti + "TAP TO CLAIM".

## Pipeline
Copy `scripts/` to a scratch folder for the project (they write next to themselves), then:

1. **Spec first** (global rule): theme, palette (3-6 tones), the 5 signature details, layout ratios.
2. **Chrome** - edit `kit.py` and run `python kit.py`:
   - `frame()` 1024x736 window (bevelled rim, ledge, caps, rivets, textured well, title plate). Swap `hazard()`/`diamond_plate()` for the theme (snow ledge = white blobby band + icicles; frosting = scalloped pink band; wood = plank rows).
   - `card(name, inner, outer)` 512x384 faces (use ScaleType Crop).
   - `button(name, top, bot, lip)` 256x120 glossy 9-slice pills: `SliceCenter = Rect.new(48, 40, 208, 74)`.
   - `ribbon()` 512x80 header, `SliceCenter = Rect.new(60, 20, 452, 56)`; `glow()` radial; `rbx_glyph()` our price glyph (never Roblox's Robux icon asset).
   - Everything is drawn at 2x and LANCZOS-downsampled; helpers: `rr_mask`, `vgrad`, `radial`, `inner_bevel`, `outline`, `drop_shadow`, `rivet`, `add_noise`.
3. **Icons** - `voxpix.Pix(w, h)` grid sprites, edit `icons.py`:
   - Keep grids coarse (**16-24 cells**). 30+ cells reads as noisy tiles; this was the first mistake.
   - `fill(mask, colour, gloss=True)` shades per region (hue-shifted: lights toward yellow, darks toward blue), `paint()` details inside a part, `dot()` single cells. Masks: `m_rect`, `m_ell`, `m_poly`, `m_rows` (ASCII art).
   - Different parts get thin ink seams automatically; `render()` adds the thick ink outline + hard shadow.
   - Draw objects axis-aligned and tilt them with `Rotation` in Roblox: rotated pixel art turns jagged.
   - Free AI image tools (local SDXL, Pollinations FLUX) were tried and were not usable for this style (grey backgrounds, fake text, mush). Procedural voxel art beat them.
4. **Review** every sheet against the references before uploading (contact sheet on a mid-dark background). Fix the top 3 issues, re-render.
5. **Upload privately**: serve the folder on `http://127.0.0.1:8765/...` and call Studio MCP `upload_image` in batches. Record every id in the project (`SHOP_ASSETS.md`) and put them in a config table (`Catalog.shopArt`).
6. **Assemble in Luau** - copy `examples/CrashShopClient.client.luau`: design-size window (1024x736) with a `Fit` UIScale + separate `PopScale` (never tween the fit scale), `card()`, `price()`, `header()`, `rays()`, `shine()`, sticker decor, reveal overlay, Studio-only `TestReveal` hook.
7. **Verify**: Play, open via the BindableEvent, `screen_capture` twice (Studio must be in front or capture times out and tweens freeze), scroll each section, check `TextFits` on every label, read the console, 3 compare-and-fix passes.

## Motion and type numbers (references/research-findings.md has sources)
- Hover 1.05 / 0.08 s Quad Out; press 0.92 / 0.05 s; release Back Out 0.12 s, on a per-button UIScale.
- Window open 0.86 -> 1, 0.32 s Back Out + blur 0 -> 14; close 0.16 s Quad In to 0.88.
- Cards cascade 0.4 -> 1, 0.35 s Back Out, 0.04 s stagger. Rays 20 deg/s, neighbours alternate direction; reveal rays 30 deg/s.
- Shine sweep: gradient Offset -1 -> 1 in 0.7 s every ~3 s, hero/premium only. Denied press: shake -5,5,-3,3,0 at 0.04 s.
- Text strokes by role: pill 2, body 2.4-2.6, button 3, header 3.5, title 4. Ink = dark tinted (24,22,38), never pure black. Round joins.
- One heavy italic family (BuilderSans ExtraBold Italic) for everything in the shop; RichText for two-tone words.
- Respect `GuiService.ReducedMotionEnabled` for every idle loop and pop.

## Monetization rules (unchanged, non-negotiable)
Prices only from `GetProductInfoAsync`; id 0 shows SOON (steel) - never a made-up price, never fake crossed-out anchors. "BEST VALUE" only when computed from real prices. Grants only on the server (ProcessReceipt with receipt ids saved, pass checks). Creating real passes/products is the user's call.

## Gotchas
- `screen_capture` returns the previous frame - capture twice. If it times out, Studio isn't in front; tweens also freeze (check `PopScale.Scale`).
- Python heredocs: a `"\n"` inside a Luau string written from Python becomes a real newline -> "Malformed string". Use `chr(92) + "n"`.
- `gsub` returns two values: wrap in parentheses before `table.insert`.
- The lihfolk hook flags `FindFirstChild(...) :: T?` followed by a nil check and `math.random` near purchases; mark verified false positives with `-- lihfolk-ignore: <id> (reason)`.
