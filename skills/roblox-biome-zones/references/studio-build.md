# Building a zone in Studio, step by step

## Contents
1. Before you start
2. Install the modules (new place only)
3. Build the shape (build_zone.lua)
4. Dress it (dress_zone.lua)
5. Course-wide updates
6. Verify and save
7. Traps

## 1. Before you start

- `list_roblox_studios` and confirm the open place is the one the user means (the throw game is placeId
  136894385734652, Team Create). Never build into another game's place.
- Read the last zone's end in Studio: `workspace.Areas:GetChildren()` and the last zone's Ground extent. The new zone's
  z0 is that end. Work out z1 from the length rule (zones.md section 3).
- Settle with the user: the biome, its references, landmarks, and whether it gets mountains (default: no, terraces).

## 2. Install the modules (new place only)

The throw game already has `ServerStorage.ZoneKit`, `TerraceKit`, `LayeredFloor` and `LayeredFloorTex`; its live
ZoneKit also has every built theme baked in. Use the live ones there. In a new place, create three ModuleScripts in
ServerStorage from `scripts/luau/ZoneKit.lua`, `TerraceKit.lua`, `LayeredFloor.lua` (set `.Source` with execute_luau),
plus a Folder `LayeredFloorTex`, and set the `SHADE` attribute on ZoneKit. The scripts assume `workspace.Areas` and a
previous zone with `Ground`, `Walls` and `Shelves`. For the first zone of a new course, set `prevZone = nil` and
`z0 = 62` in build_zone.lua: it creates `workspace.Areas` if needed and skips opening an end wall and copying shelves.

## 3. Build the shape

Fill `build_zone.lua` CONFIG (names, z range, colours, image ids, patches, terrace settings) and run it in Edit mode.
It returns a one-line report; a 1900-stud zone came to roughly 6-9K parts. Then screen_capture from above the canyon
and from the throw camera's view, and check:
- the floor joins the previous zone with no gap, step or leftover end wall;
- the floor does not read as one repeating tile (patches visible, specks scattered);
- terraces rise gently from the wall tops, nothing sticks into the canyon (|x| < 60).

## 4. Dress it

Import the prop pack (assets.md section 4), fill `dress_zone.lua` CONFIG with the pack folder and prop names, run it.
Look again: groves should clump with clearings between them; ledges dotted, not carpeted; landmarks on plateaus only.
Tune counts and re-run (it replaces what it made).

Typical counts for a ~1900-stud zone (The Sift): 50 floor props, 90 ledge props, ~400 grove trees + ~1,200 undergrowth
from 1,300 tries, 30 large landmarks + 4 arches, ~1,600 ground-cover pieces in all.

## 5. Course-wide updates

- **ZoneLighting** (`StarterPlayerScripts.ZoneLighting`): one entry per zone in `local ZONES = {`, blended by camera Z
  over `fade` studs. dress_zone.lua inserts it from CONFIG.look. Dark biomes: low ClockTime/Brightness, coloured
  Ambient. Bright biomes: Haze 1-1.5 in a tinted AtmoColor.
- **ThrowZones** (`ReplicatedStorage.ThrowEvents.ThrowZones`): dress_zone.lua appends the List entry. `MAX_Z`,
  `ZoneStrength` and the luck cap are balance: ask the user, then edit and re-run the balance sim.
- **Distance lines**: rebuilt every 50 studs over the new range (dress_zone.lua).
- **CourseShell**: set `Z1` in `course_shell.lua` to the new end and re-run it, or far throws land in empty void while
  the real zone streams in.

## 6. Verify and save

- Play-test a max-strength throw into the new zone if possible (or move the camera along it): no void, no hitches.
- Check the Output for errors from ZoneLighting and the throw HUD (the new zone name and colours show up).
- `save_place` and confirm it returns **Saved** (or NotNeeded when Team Create already has it). Work was lost once.
- Set `workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed` after captures (a timed-out capture leaves it
  Scriptable).
- Tell the user what was built (counts), what was not verified, and the balance question if MAX_Z was left alone.

## 7. Traps

| Trap | Fix |
|---|---|
| Edit-mode `require` returns the OLD module after you edit its Source | require a Clone: `local c=ms:Clone() c.Parent=ms.Parent local K=require(c) c:Destroy()` |
| `K.segment(..., {river=...})` | Don't. The user does not want streams; also it only works with cx on +x (~44) |
| A texture repeats along a long part | LayeredFloor chops floors; never one long textured part |
| Props float or sink after terracing | `T.seat(part, {Z.Terraces, Z.Shelves, Z.Walls}, 0.3)` re-drops them |
| Imported pack is nested in a folder | move the `_Node` children up to `ServerStorage.<Pack>` |
| Decal id in a Texture shows nothing | convert with InsertService:LoadAsset(decalId) (assets.md section 3) |
| Lights inside a big mesh do nothing | light it from outside, or add Neon parts |
| Screen capture times out with Studio on another Space | bring Studio to the current Space; reset the camera to Fixed |
| A structure over the canyon blocks throws | keep every landmark at |x| > 100 |
| Stepped rectangular "cave" walls | rejected as blocky and repeating; use terraces or noise mountains |
