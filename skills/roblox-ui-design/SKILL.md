---
name: roblox-ui-design
description: Visual design for Roblox interfaces — picking a style, colour palette, typography, spacing and hierarchy; styling panels, buttons, cards, bars and icons with UICorner, UIStroke, UIGradient, shadows and 9-slice images; designing HUDs, shops, inventories, rarity systems, currency displays, notifications and menus that look professional and consistent; and making or sourcing icons and UI art. Use this whenever the user wants UI to look good, modern, clean, cartoony, simulator-style or "like a popular game", asks for a redesign or restyle, a theme, colours, fonts or icons, or says the UI looks ugly, plain, amateur, cluttered or inconsistent. Use together with roblox-ui, which covers layout, scaling and input.
---

# Roblox UI design

roblox-ui makes an interface work on every screen. This skill makes it look designed. Most amateur Roblox UI fails in the same few ways: default grey frames, five unrelated colours, inconsistent corner radii and spacing, tiny low-contrast text, and no visual hierarchy. Fixing those gets most of the way to "professional".

## Decide the style first

Look at the game (screenshots of the world, existing UI) and pick one direction, then apply it everywhere:

| Style | Looks like | Fits |
|---|---|---|
| Cartoony / simulator | Thick dark outlines, very rounded corners, bright saturated gradients, chunky bold font, drop shadows, bouncy animation | Simulators, tycoons, pet games, obbies |
| Clean / modern | Flat or subtle gradients, thin or no strokes, medium rounding, lots of spacing, restrained colour | Shooters, RPG menus, social games |
| Dark / sleek | Dark translucent panels, thin light strokes, one bright accent, sharp or slightly rounded corners | Competitive, horror, sci-fi |
| Themed | Wood/parchment, sci-fi panels, pixel art — made with 9-slice images | Fantasy RPGs, strongly themed worlds |

If the place already has UI, match it rather than introducing a second style, unless the user asked for a redesign.

## Design tokens

Define these once in a ModuleScript (`UITheme`) and read from it everywhere, so restyling is a one-file change and nothing drifts:

- **Colours**: one background, one surface (panel), one raised surface (cards/buttons on a panel), one primary accent, one secondary accent, text primary/secondary, and semantic colours — success/buy (green), danger/close (red), warning, currency colours. Avoid pure black, pure white and pure primaries; slightly tinted and desaturated versions look more deliberate.
- **Corner radius**: one small, one large (e.g. 8 and 16 px for cartoony; 4 and 8 for modern). Nested elements use a smaller radius than their container.
- **Spacing**: one scale (4, 8, 12, 16, 24). All paddings and gaps come from it.
- **Stroke**: one thickness for panels, one for text.
- **Fonts**: one display font for titles and numbers, one readable font for body text, at most. Chunky rounded fonts (Fredoka One, Luckiest Guy style) for cartoony; Gotham/Montserrat/Builder Sans families for clean. Set through `FontFace` so weight can be chosen.
- **Animation**: one standard duration and easing (see roblox-ui).

## Hierarchy and layout

- Each screen has one most-important thing. Make it the largest, brightest or most central; everything else steps down in size, contrast or saturation.
- Group related items by proximity and a shared container; separate groups with space rather than lines.
- Align to a grid. Uneven margins and nearly-aligned edges are what the eye reads as "off".
- Leave space. Padding inside panels of at least the medium spacing step; crowded UI looks cheap.
- HUD: status top-left or top-centre, currency top or right side, main action buttons on the left or right edge at mid-height (on mobile the bottom corners belong to the thumbstick and jump button), minimal centre-screen clutter. The HUD is seen constantly, so keep it small and quiet; menus can be louder.

## Building blocks

- **Panel**: Frame + `UICorner` + `UIStroke` + optional `UIGradient` (a subtle top-to-bottom shift of 5–10 % brightness reads as depth) + `UIPadding`. A header strip in the accent colour with the title and a close button anchors it.
- **Shadow / depth**: Roblox has no shadow property. Options: a slightly larger, darker, semi-transparent rounded Frame behind and offset a few pixels down; a 9-sliced soft shadow image; or the cartoony "bottom lip" — a darker copy of the button 3–5 px lower, so the button looks raised and can sink on press.
- **Button**: clearly a button — filled, rounded, with contrast against its panel. Primary action in the accent colour; secondary actions quieter; destructive in red. Text or icon centred with padding. States: hover (lighter), pressed (darker and scaled/sunk), disabled (desaturated, lower contrast), all from the theme.
- **Stroke rules**: `UIStroke` on a TextLabel outlines the text (`ApplyStrokeMode = Contextual`); on a Frame it borders the frame (`Border`). Thick dark text strokes are the signature of the simulator style and keep text legible over the 3D world.
- **Gradient**: `UIGradient` with `Rotation = 90` for vertical. Keep both stops in the same hue family. It multiplies with the object's colour, so set the base colour white when the gradient defines the colours. An animated `Offset` gives a shine sweep on rare items or buy buttons.
- **Images**: `ImageLabel` with `ScaleType = Slice` and `SliceCenter` for themed panels and buttons that must stretch without distorting corners. `ScaleType = Fit` for icons so they never stretch.
- **Bars** (health, XP, progress): rounded background track, fill Frame sized by scale and tweened, optional lighter strip on top for gloss, a delayed "damage" bar behind the fill for health, text overlaid with a stroke. Use `ClipsDescendants` or a `UIGradient` transparency cutoff so rounded ends stay round at low values.
- **Cards** (shop items, inventory slots): square or fixed aspect, icon area on top, name and price below, rarity shown by background gradient and stroke colour. Selected state: thicker bright stroke and slight scale.

## Colour systems players already know

- **Rarity**: grey (common), green (uncommon), blue (rare), purple (epic), gold/orange (legendary), red or rainbow/animated (mythic). Follow it; players read it instantly. Increase effects with rarity — glow, shine sweep, particles on the icon.
- **Buy/confirm** green, **cancel/close** red, **Robux** shown with the Robux icon, **premium/VIP** gold.
- Currency: an icon plus an abbreviated number in a pill, the same icon everywhere that currency appears.

## Text

- Sizes: establish three or four (title, heading, body, caption) and stick to them. Minimum body size readable on a phone.
- Contrast: light text on dark panels or dark on light; over the 3D world always use a stroke or a backing pill.
- Short labels. Numbers abbreviated (1.2K, 3.4M) and right-aligned or centred consistently. Avoid all-caps for sentences; fine for short button labels.
- Rich text (`RichText = true`) for coloured or bold words within a line.

## Icons and art

- Icons should share one style: same stroke weight, same level of detail, same perspective. Mixing flat glyphs with 3D-rendered icons looks broken.
- Sources: `search_asset` for icon images when Studio tools are available; simple shapes built from Frames and UICorners; text/emoji glyphs as a stopgap; image generation tools if available; or art from the user. Item icons can be rendered from the item's 3D model — a `ViewportFrame` showing the model live, or a transparent-background render from Blender (see blender skill) uploaded as an image.
- Uploading local images needs an upload tool (check for one) or the user to upload through Studio/Creator Dashboard.
- White icons tint with `ImageColor3`, so one asset serves every state and theme.

## Polish

- Consistent motion: panels scale/fade in, buttons respond to hover and press, numbers tick, new items pop. See roblox-ui for the tween patterns and roblox-game-feel for reward moments.
- Every interactive element gives feedback on press, including sound (roblox-audio).
- Empty states ("No pets yet"), loading states and disabled states are designed, not left blank.
- Notification badges (small red dot or count) draw attention to new things; use them sparingly.

## Working method

0. When the user gives reference screenshots (their own game or a game whose feel they like), extract the design tokens from them first: sample exact colours from pixels, measure corner radii, stroke widths, spacing and font sizes relative to screen size, and write them into the theme module. Use them exactly. No reference from the user? Pick one from `C:\Vaults\fwjelaa\fwjelaa vault\80 Reference Library`: `ui-styles` (36 named styles, incl. `130-real-game-guis` of real Roblox games), `ui-screenshots`, and `ui-icons` (3,100 icons). Icons can also come from `Downloads\UI Icon Pack` / `Icons Pack` (check each folder's license). After building, capture each screen and compare it side by side with its reference; iterate until they match, then check phone layout. Wire every button to real behaviour (no dead buttons).
1. Capture the current UI and the game world (`screen_capture`) and state the chosen style and tokens in a few lines.
2. Create or update the theme module, then build one representative screen fully — a panel, a primary button, a card — and capture it.
3. Check it at phone and desktop sizes (roblox-ui), fix, then apply the same components to the remaining screens.
4. Final pass for consistency: every radius, spacing, colour and font should trace back to the theme. Anything that doesn't is a mistake or a new token.

Taste is the user's call. Show a capture early, before styling everything, and adjust to their reaction.
