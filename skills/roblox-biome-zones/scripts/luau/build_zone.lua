-- build_zone.lua: run in Studio EDIT mode (execute_luau). Builds the bare shape of ONE new biome zone at the end of the
-- canyon, the way The Sift was built:
--   1. stores the zone's image ids (cliff, rim, floor base, patches, specks) and registers its ZoneKit theme
--   2. opens the previous zone's end wall (K.openEnd) and lays floor, stepped walls, underside and bounds (K.segment)
--   3. copies the previous zone's outer Shelves, stretched to the new length, and adds plateau Tops (x 130..280, y 28)
--   4. chops the floors into layered cells + world-space noise patches (LayeredFloor)
--   5. noise-terraces both plateaus (TerraceKit)
-- Props, lights, particles, lighting, the zone list and distance lines are dress_zone.lua. Run this first, LOOK at it,
-- then dress it. Re-running rebuilds the zone from scratch (it destroys workspace.Areas[CONFIG.zone] first).
-- Needs in ServerStorage: ZoneKit, LayeredFloor, TerraceKit (scripts/luau/*.lua) and a Folder named LayeredFloorTex.
-- First zone of a brand-new course: set prevZone = nil and z0 = 62 (the canyon start; the start line is at z 50).
local CONFIG = {
	zone = "MyZone",                 -- Model name under workspace.Areas, no spaces (e.g. "CrystalCaves")
	key = "myzone",                  -- lowercase key: theme name in ZoneKit and attribute prefix in LayeredFloorTex
	label = "MyZone",                -- suffix for wall part names (e.g. "T1_Crystal")
	prevZone = "TheSift",            -- the zone this one continues (its end wall is opened); nil = first zone of a new course
	z0 = 11180, z1 = 13260,          -- z0 = previous zone's z1; length = previous length + ~180 (references/zones.md)
	floorCol = Color3.fromRGB(230, 110, 112),   -- floor / rim top colour (match the floor base tile)
	lowCol = Color3.fromRGB(184, 70, 68),       -- cliff body colour (the middle tone of the cliff palette)
	tex = {                          -- IMAGE ids ("rbxassetid://..."), not decal ids: see references/assets.md
		low = "rbxassetid://0",      -- <key>_low.png   cliff tile, 32 studs
		rim = "rbxassetid://0",      -- <key>_rim.png   cliff tile with the lip, 32 studs
		base = "rbxassetid://0",     -- <key>_base.png  8-stud checker floor base
		specks = "rbxassetid://0",   -- <key>_specks.png 64-stud RGBA overlay
		patches = {                  -- <key>_<name>.png no-checker floor patch tiles (0-2 of them)
			moss = "rbxassetid://0",
		},
	},
	-- floor noise patches (LayeredFloor): first match wins; thr ~0.15 (lots) .. 0.4 (rare); scale = blob size in studs
	patches = {
		{ tex = "moss", col = Color3.fromRGB(58, 150, 136), scale = 26, thr = 0.38, off = 19 },
	},
	-- plateau terraces (TerraceKit). alt = a patch name above (or nil); maxL 6-8; scale 95 (hilly) .. 120 (gentle)
	terrace = { col = Color3.fromRGB(230, 110, 112), alt = "moss", altCol = Color3.fromRGB(58, 150, 136), altThr = 0.42,
		maxL = 7, scale = 110, seed = 91 },
	seed = 71,
}

local SS = game:GetService("ServerStorage")
local C = CONFIG
assert(not C.tex.low:find("://0$"), "fill in CONFIG.tex with the uploaded image ids first")
local function fresh(ms) local c = ms:Clone() c.Parent = ms.Parent local m = require(c) c:Destroy() return m end   -- Edit-mode require caches
local K, LF, T = fresh(SS.ZoneKit), fresh(SS.LayeredFloor), fresh(SS.TerraceKit)
local Areas = workspace:FindFirstChild("Areas")
if not Areas then Areas = Instance.new("Folder") Areas.Name = "Areas" Areas.Parent = workspace end
local prev = C.prevZone and Areas:FindFirstChild(C.prevZone)
assert(prev or not C.prevZone, "previous zone not found: " .. tostring(C.prevZone))

-- 1. textures + theme
local store = SS:FindFirstChild("LayeredFloorTex") or Instance.new("Folder")
store.Name = "LayeredFloorTex" store.Parent = SS
store:SetAttribute(C.key .. "_base", C.tex.base)
store:SetAttribute(C.key .. "_specks", C.tex.specks)
for name, id in pairs(C.tex.patches) do store:SetAttribute(C.key .. "_" .. name, id) end
local th = K.addTheme(C.key, { floor = C.tex.base, floorCol = C.floorCol, low = C.tex.low, rim = C.tex.rim,
	lowCol = C.lowCol, name = C.label })

-- 2. canyon shell
if prev then K.openEnd(prev, C.z0) end
local old = Areas:FindFirstChild(C.zone) if old then old:Destroy() end
local m = Instance.new("Model") m.Name = C.zone m.Parent = Areas
K.segment(m, C.z0, C.z1, th, { endWall = true })            -- NO river option: the user does not want streams

-- 3. outer shelves copied from the previous zone, then plateau tops
local SH = Instance.new("Folder") SH.Name = "Shelves" SH.Parent = m
local rng = Random.new(C.seed)
local copied = 0
local ps = prev and prev:FindFirstChild("Shelves")
for _, p in ipairs(ps and ps:GetChildren() or {}) do
	if p:IsA("BasePart") and p.Name ~= "Top" then
		local q = p:Clone()
		local b = p.Position.Z + p.Size.Z / 2                  -- continue from where the old shelf ends,
		local z0, z1 = b, C.z1 - math.max(0, C.z0 - b)          -- keeping its inset from the zone's end
		if z1 - z0 > 8 then
			q.Size = Vector3.new(q.Size.X, q.Size.Y, z1 - z0) q.Position = Vector3.new(q.Position.X, q.Position.Y, (z0 + z1) / 2)
			q.Color = C.lowCol
			for _, t in ipairs(q:GetChildren()) do if t:IsA("Texture") and t.Name ~= "Shade" then t.Texture = C.tex.low end end
			q.Parent = SH copied += 1
		else q:Destroy() end
	end
end
for _, sd in ipairs({ 1, -1 }) do
	local p = Instance.new("Part") p.Name = "Top" p.Anchored = true p.Material = Enum.Material.SmoothPlastic p.Color = C.floorCol
	p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = Vector3.new(150, 8, C.z1 - C.z0) p.Position = Vector3.new(sd * 205, 24, (C.z0 + C.z1) / 2) p.Parent = SH
	for _, f in ipairs({ Enum.NormalId.Left, Enum.NormalId.Right, Enum.NormalId.Front, Enum.NormalId.Back }) do
		local t = Instance.new("Texture") t.Texture = C.tex.rim t.Face = f t.StudsPerTileU = 32 t.StudsPerTileV = 32
		t.OffsetStudsU = rng:NextInteger(0, 31) t.Parent = p                   -- rim faces keep V = 0 so the lip stays on top
	end
end

-- 4. layered floors
local pt = {}
for _, pc in ipairs(C.patches) do
	table.insert(pt, { tex = C.key .. "_" .. pc.tex, col = pc.col, scale = pc.scale, thr = pc.thr, off = pc.off })
end
LF.CFG[C.zone] = { base = C.key .. "_base", specks = C.key .. "_specks", seed = C.seed, patches = pt }
local a = LF.floors(C.zone)
local b = #pt > 0 and LF.patches(C.zone) or "no patches"

-- 5. terraces on both plateaus
local tc = C.terrace
local n = T.build(m, { xa = 94, xb = 278, z0 = C.z0 + 8, z1 = C.z1 - 8, seed = tc.seed, step = 3, cell = 4, maxL = tc.maxL,
	rampStart = 94, scale = tc.scale, base = C.tex.base, specks = C.tex.specks, side = C.tex.rim, col = tc.col,
	alt = tc.alt and C.tex.patches[tc.alt] or nil, altCol = tc.altCol, altThr = tc.altThr })

local parts = 0 for _, d in ipairs(m:GetDescendants()) do if d:IsA("BasePart") then parts += 1 end end
workspace.CurrentCamera.CameraType = Enum.CameraType.Fixed         -- a timed-out capture can leave it Scriptable
return ("%s %d-%d (%d long): shelves copied %d | %s | %s | terraces %d | %d parts total")
	:format(C.zone, C.z0, C.z1, C.z1 - C.z0, copied, a, b, n, parts)
