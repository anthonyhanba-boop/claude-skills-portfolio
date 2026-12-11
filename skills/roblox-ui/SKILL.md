---
name: roblox-ui
description: Building Roblox GUIs that look right on every device — ScreenGui setup, Scale vs Offset sizing, layout objects and constraints, mobile/console/PC input, safe areas, tweened animations, and client UI code structure. Use this whenever creating or fixing any Roblox interface (menus, shops, HUDs, inventories, health bars, buttons, notifications, loading screens, BillboardGuis), or when the user says the UI is cut off, stretched, tiny on phone, overlapping, or "looks bad on mobile".
---

# Roblox UI

Most Roblox players are on phones. A UI built by eye on a 1080p Studio viewport and sized in pixels will be broken for the majority of the audience, so design for the small screen first and verify at several sizes.

This skill covers making UI work; for making it look good (style, colour, typography, icons), see roblox-ui-design.

## ScreenGui setup

- Put ScreenGuis in `StarterGui`; they are copied into each player's `PlayerGui`. Client code reaches them through `player:WaitForChild("PlayerGui")`, never through `StarterGui`.
- Set `ResetOnSpawn = false` for anything that should survive death (menus, HUD, shop). Leaving it on re-clones the GUI on every respawn, which resets state and breaks script references.
- Set `ZIndexBehavior = Sibling` and use `DisplayOrder` to layer whole ScreenGuis (HUD below menus below modals below notifications).
- Decide on insets deliberately: `ScreenInsets` controls whether the GUI avoids the top bar and device notches. Full-screen backgrounds should cover the whole screen; interactive elements should stay inside the safe area.
- One ScreenGui per feature (HUD, Shop, Inventory) keeps things toggleable by `Enabled`.

## Sizing

`UDim2.new(scaleX, offsetX, scaleY, offsetY)` — Scale is a fraction of the parent, Offset is pixels.

- Use **Scale** for the size and position of containers so they follow the screen.
- Scale alone stretches things: a square at `(0.2, 0, 0.2, 0)` is a rectangle on any non-square screen. Add a `UIAspectRatioConstraint` to anything that must keep its shape (icons, square buttons, cards, most panels).
- Use **Offset** for things that should stay constant: stroke thickness, small paddings, corner radii (or use Scale corner radius for pills).
- Clamp with `UISizeConstraint` so panels don't become huge on ultrawide or microscopic on phones.
- Set `AnchorPoint` to match the position: centred element → `AnchorPoint (0.5, 0.5)` with `Position (0.5, 0, 0.5, 0)`; bottom-right HUD → `AnchorPoint (1, 1)` with `Position (1, -12, 1, -12)`.

## Layout

Let layout objects do the positioning instead of hand-placing children:

- `UIListLayout` for rows/columns (supports flex and wraps), `UIGridLayout` for uniform grids like inventories, `UIPadding` for inner margins, `UICorner` and `UIStroke` for styling.
- `AutomaticSize` for containers that should grow to fit content (tooltips, text bubbles, list contents).
- `ScrollingFrame`: set `AutomaticCanvasSize = Y` with `CanvasSize = (0,0,0,0)` so the canvas follows the list; set `ScrollBarThickness` reasonably for touch.
- Use `LayoutOrder` (with `SortOrder = LayoutOrder`) rather than relying on names for ordering.

## Text

- `TextScaled = true` with a `UITextSizeConstraint` (min ~10, sensible max) keeps text readable without ballooning.
- Leave room for longer strings: translated text and big numbers overflow fixed boxes. Abbreviate large numbers (1.2K, 3.4M).
- Use a `UIStroke` on text over busy backgrounds for contrast.
- Any player-typed text shown to others must be filtered on the server (`TextService:FilterStringAsync`) first.

## Input across devices

- Use `GuiButton.Activated` for clicks — it fires for mouse, touch, and gamepad. `MouseButton1Click` misses some inputs.
- Touch targets at least ~44×44 pixels with gaps between them; thumbs are imprecise.
- Keep important buttons away from the bottom-left (thumbstick) and bottom-right (jump button) on mobile, and away from the top-left Roblox menu buttons.
- Hover effects (`MouseEnter`) don't exist on touch; never hide essential information behind hover.
- For action buttons that should also have a key and a mobile button, `ContextActionService:BindAction(name, fn, true, Enum.KeyCode.E)` creates the touch button for you.
- For gamepad/console, make sure menus are navigable: set `GuiService.SelectedObject` when opening a menu and keep elements `Selectable`.
- Detect input type from `UserInputService` (preferred/last input type) rather than guessing from screen size, and react when it changes.

## Animation

Use `TweenService` for transitions; short and consistent (0.15–0.3 s, `Quad`/`Back` easing, `Out` direction) feels responsive.

```lua
local TweenService = game:GetService("TweenService")
local info = TweenInfo.new(0.2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)

local function open(frame: Frame)
	frame.Visible = true
	frame.Size = UDim2.fromScale(0, 0)
	TweenService:Create(frame, info, { Size = UDim2.fromScale(0.5, 0.6) }):Play()
end
```

- Animate a `UIScale` child for pop/press effects instead of tweening Size — it doesn't fight layout objects and scales children too.
- Cancel or reuse the previous tween when a button is spammed, or tweens fight and the UI ends in a half state.
- Hide with `Visible = false` (or ScreenGui `Enabled = false`) after the close tween finishes so hidden UI stops costing layout and input.

## UI code structure

- UI logic lives in LocalScripts/client modules. The server never touches PlayerGui directly; it sends data through remotes or replicated attributes/values and the client renders.
- Keep one function that renders from state (`render(coins)`), called on first load and on every change — not scattered property writes. That guarantees the UI is right after a respawn or late join.
- The client UI displays; it does not decide. A buy button fires a request, and the server validates and replies. Disabled/greyed buttons are a convenience, not a security measure.
- For repeated elements (inventory slots, shop cards), keep one template instance, `:Clone()` it per item, and destroy/reuse clones on refresh. Disconnect their connections or destroy them so they don't leak.

## World-space UI

- `BillboardGui` for name tags/health bars: set `MaxDistance`, use Scale size with `StudsOffset`, and keep the count down — hundreds of billboards are expensive.
- `SurfaceGui` for in-world screens/signs: tune `PixelsPerStud`; for interactive ones parent to PlayerGui with `Adornee` set so buttons work.

## Verify before calling it done

Check the result at phone size (roughly 812×375 landscape), tablet, and 1920×1080 using Studio's device emulator, by screenshot if tools allow. Look for: elements off-screen or under the notch/top bar, squashed aspect ratios, unreadable text, overlapping buttons, and scroll lists that don't scroll. If you can't view it, say so and list what the user should check.
